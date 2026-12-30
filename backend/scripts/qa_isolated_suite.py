"""Run all Django tests inside an ephemeral local PostgreSQL cluster only."""
import os, sys, tempfile, subprocess, socket, secrets, logging, unittest, io, time
from pathlib import Path
backend = Path(__file__).resolve().parents[1]
os.chdir(backend)
sys.path.insert(0, str(backend))
pg = Path(os.environ.get('QA_PG_BIN', 'C:/Program Files/PostgreSQL/18/bin'))

def run(*a):
    with (root / 'ctl.log').open('ab') as log:
        r = subprocess.run([str(pg / (a[0] + '.exe')), *a[1:]], stdin=subprocess.DEVNULL, stdout=log, stderr=log)
    if r.returncode:
        print((root / 'ctl.log').read_text(errors='replace')[-450:])
        raise RuntimeError(a[0])
with tempfile.TemporaryDirectory(prefix='cmhp_qa_') as tmp:
    root = Path(tmp)
    data = root / 'cluster'
    pw = secrets.token_hex(24)
    pf = root / 'pw'
    pf.write_text(pw)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = str(sock.getsockname()[1])
    run('initdb', '-D', data, '--auth=scram-sha-256', '-U', 'qa_synthetic', '--pwfile', pf, '--no-sync', '--locale=C', '-E', 'UTF8')
    run('pg_ctl', '-D', data, '-l', root / 'pg.log', '-o', f'-h 127.0.0.1 -p {port} -c max_connections=125 -c shared_buffers=40MB -c synchronous_commit=off', '-w', 'start')
    try:
        from django.conf import settings
        from config.settings import local
        conf = {k: getattr(local, k) for k in dir(local) if k.isupper()}
        conf.update(DATABASES={'default': dict(ENGINE='django.db.backends.postgresql', NAME='postgres', USER='qa_synthetic', HOST='127.0.0.1', PORT=port, PASSWORD=pw)}, DEBUG=False, MEDIA_ROOT=root / 'media', ALLOWED_HOSTS=['testserver'], SECRET_KEY=secrets.token_hex(48), PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'], EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
        conf['SIMPLE_JWT'] = {**conf['SIMPLE_JWT'], 'SIGNING_KEY': secrets.token_hex(48)}
        settings.configure(**conf)
        import django
        django.setup()
        logging.disable(logging.CRITICAL)
        from django.db import connection, connections, transaction
        from django.apps import apps
        with connection.cursor() as cur:
            cur.execute('show data_directory')
            if Path(cur.fetchone()[0]).resolve() != data.resolve():
                raise RuntimeError('Wrong cluster')
        if not __debug__:
            raise RuntimeError('QA assertions must be enabled')
        if len(sys.argv) > 1 and sys.argv[1] != 'tests':
            mode = sys.argv[1]
            from django.core.management import call_command
            from django.test.utils import setup_test_environment
            call_command('migrate', interactive=False, verbosity=0)
            call_command('migrate', check=True, verbosity=0)
            setup_test_environment()
            from concurrent.futures import ThreadPoolExecutor
            import threading, collections, math

            def race(n, fn):
                barrier = threading.Barrier(n, timeout=150)

                def once(j):
                    try:
                        try:
                            connection.ensure_connection()
                        except Exception:
                            barrier.abort()
                            raise
                        barrier.wait()
                        start = time.perf_counter()
                        try:
                            out = fn(j)
                        except Exception as e:
                            out = type(e).__name__
                        return (out, round((time.perf_counter() - start) * 1000, 1))
                    finally:
                        connections.close_all()
                with ThreadPoolExecutor(n) as pool:
                    t = time.perf_counter()
                    results = list(pool.map(once, range(n)))
                    elapsed = time.perf_counter() - t
                    ms = sorted((x[1] for x in results))
                    return (collections.Counter((x[0] for x in results)), round(sum(ms) / n, 1), [ms[math.ceil(p * n) - 1] for p in (0.5, 0.95, 0.99)], round(n / elapsed, 2))

            if mode == 'restore':
                from tests.test_material_issues import MaterialIssueTestCase
                from apps.stock_movements.services import post_material_issue
                from tests.test_dispatch_invoice import DispatchInvoicePostgreSQLTests as D
                from apps.bmr.models import BMRDocument, DispatchRecord, OrderDispatchAuditLog
                from apps.quality.models import BatchQualityCase
                D.setUpTestData()
                d = D()
                import psycopg

                def cli(exe, *args):
                    child = subprocess.run([pg / (exe + '.exe'), '-h', '127.0.0.1', '-U', 'qa_synthetic', '-p', port, *args], env={**os.environ, 'PGPASSWORD': pw}, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                    if child.returncode:
                        raise RuntimeError(exe, child.stderr[-200:])
                cli('pg_dump', '-Fc', '-f', root / 'qa.dump', 'postgres')
                cli('createdb', 'qa_restore')
                cli('pg_restore', '-d', 'qa_restore', '--exit-on-error', root / 'qa.dump')
                with psycopg.connect(user='qa_synthetic', password=pw, dbname='qa_restore', host='127.0.0.1', port=port) as restored:
                    assert Path(restored.execute('show data_directory').fetchone()[0]).resolve() == data.resolve()
                    print('restore', (root / 'qa.dump').stat().st_size, restored.execute('select count(*) from django_migrations').fetchone())
                connections.close_all()
                connection.settings_dict['NAME'] = 'qa_restore'
                with connection.cursor() as cur:
                    cur.execute('select current_database()')
                    assert cur.fetchone()[0] == 'qa_restore'
                call_command('check', verbosity=0)
                print('coa', BatchQualityCase.objects.get().coa_status, 'BMR', BMRDocument.objects.count())
                counts, *stats = race(10, lambda j: d.confirm().status_code)
                print('dispatch', counts, stats)
                assert counts == {200: 10}
                assert DispatchRecord.objects.count() == OrderDispatchAuditLog.objects.count() == 1
                assert DispatchRecord.objects.get().lines.get().quantity == 10
                from apps.bmr.models import DocumentRevision
                frozen = DocumentRevision.objects.get(kind="invoice")
                assert frozen.payload["dispatch_id"] == DispatchRecord.objects.get().pk
                assert frozen.payload["data"]["total"] == 106
                print("immutable invoice", frozen.version, frozen.payload["data"]["total"])
                print('dispatch count', DispatchRecord.objects.count(), OrderDispatchAuditLog.objects.count(), list(DispatchRecord.objects.values_list('batch_no', flat=True)))
                print('shipment', list(DispatchRecord.objects.values_list('lines__quantity', flat=True)))
                i = MaterialIssueTestCase()
                i.setUp()
                drafts = [i._create_issue('40').json() for _ in range(2)]

                def issue(j):
                    r = drafts[j]
                    return post_material_issue(actor=i.user, material_issue_id=r['id'], expected_version=r['version']).status
                counts, *stats = race(2, issue)
                print('issues', counts, stats)
                assert counts == {'POSTED': 1, 'ValidationError': 1}
                from apps.stock_movements.models import IssueLotAllocation
                print('lot splits', list(IssueLotAllocation.objects.values_list('quantity', flat=True)))
                assert IssueLotAllocation.objects.get().quantity == 40
            elif mode == 'browser':
                import json, threading
                from django.core.wsgi import get_wsgi_application
                from wsgiref.simple_server import make_server, WSGIRequestHandler
                from tests.test_batch_quality import BatchQualityTestCase
                from tests.test_dispatch_invoice import DispatchInvoicePostgreSQLTests as D
                from apps.bmr.models import DispatchRecord, OrderDispatchAuditLog
                from apps.quality.models import BatchQualityCase
                from django.conf import settings
                settings.ALLOWED_HOSTS = ['127.0.0.1', 'testserver']
                q = BatchQualityTestCase()
                q.setUp()
                D.setUpTestData()
                from apps.permissions.models import UserPageAccess
                D.actor.page_access_configured = True
                D.actor.save(update_fields=["page_access_configured"])
                for key in ("dispatch", "production"):
                    UserPageAccess.objects.create(user=D.actor, page_key=key, can_view=True, can_edit=True)
                from tests.test_material_issues import MaterialIssueTestCase
                from apps.stock_movements.models import IssueLotAllocation
                inventory = MaterialIssueTestCase()
                inventory.setUp()
                draft = inventory._create_issue("20")
                assert draft.status_code == 201
                fixtures = dict(store=inventory.store.pk, issue=draft.json()["id"], version=draft.json()["version"])
                for label, user in [('qc', q.operator), ('qa', q.qa_signer), ('dispatch', D.actor), ('warehouse', inventory.user)]:
                    key = secrets.token_urlsafe()
                    user.set_password(key)
                    user.save(update_fields=['password'])
                    fixtures[label] = dict(username=user.username, password=key)
                fixtures.update(company=q.company.pk, other=q.other_company.pk, plan=q.plan.pk, shipment=D.company.pk, order=D.order.pk)
                app = get_wsgi_application()

                class Quiet(WSGIRequestHandler):

                    def log_message(self, *args):
                        pass
                client = Path('../frontend-junior/src/features/dispatch/dispatchProgress.js').read_text(encoding='utf8')

                bundle = subprocess.run(
                    ["node", "--input-type=module"], cwd=backend.parent / "frontend-junior",
                    input=(backend / "scripts" / "qa_bundle.mjs").read_bytes(), check=True,
                    stdout=subprocess.PIPE, env={k:v for k,v in os.environ.items() if not k.startswith("VITE_")},
                ).stdout.decode("utf8")

                def serve(env, start):
                    path = env['PATH_INFO']
                    if path == '/ui.js':
                        start('200 OK', [('Content-Type', 'text/javascript'), ('Cache-Control', 'no-store')])
                        return [bundle.encode()]
                    if path in ('/', '/progress.js', '/fixture'):
                        body = {'/': html, '/progress.js': client, '/fixture': json.dumps(fixtures)}[path]
                        mime = {'/': 'text/html', '/progress.js': 'text/javascript', '/fixture': 'application/json'}[path]
                        start('200 OK', [('Content-Type', mime), ('Cache-Control', 'no-store')])
                        return [body.encode()]
                    def note(status, headers, *args):
                        print(env['REQUEST_METHOD'], path, status.split()[0])
                        return start(status, headers, *args)
                    return app(env, note)
                html = (backend / "scripts" / "qa_browser.html").read_text(encoding="utf8")
                with make_server('127.0.0.1', 0, serve, handler_class=Quiet) as server:
                    worker = threading.Thread(target=server.serve_forever, daemon=True)
                    worker.start()
                    try:
                        result = subprocess.run(['C:/Program Files/Google/Chrome/Application/chrome.exe', '--headless=new', '--user-data-dir=' + str(root / 'browser'), '--no-first-run', '--disable-background-networking', '--virtual-time-budget=60000', '--dump-dom', f'http://127.0.0.1:{server.server_port}/'], capture_output=True, timeout=100)
                        print('Chrome', result.returncode, result.stdout.split(b'<body>')[-1].split(b'<')[0][:210])
                        assert b'<body>PASS' in result.stdout
                        assert BatchQualityCase.objects.filter(company=q.company, qa_release_status='APPROVED').count() == 1
                        assert IssueLotAllocation.objects.get().quantity == 20
                        assert DispatchRecord.objects.count() == OrderDispatchAuditLog.objects.count() == 1
                    finally:
                        server.shutdown()
                        worker.join()
            elif mode == 'search':
                from tests.test_batch_quality import BatchQualityTestCase
                from apps.catalog.views import MaterialListCreateView
                from apps.catalog.models import Material
                from apps.products.models import Product
                from rest_framework.test import APIRequestFactory, force_authenticate

                def req(view, user, kw, body=None):
                    f = APIRequestFactory()
                    request = f.get('/?page_size=25&search=9999') if body is None else f.post('/', body, format='json')
                    force_authenticate(request, user=user)
                    resp = view.as_view()(request, **kw)
                    resp.render()
                    return resp.status_code
                q = BatchQualityTestCase()
                q.setUp()

                Material.objects.bulk_create([Material(code=f'QA{x}', name=f'QA material {x}', kind='RAW_MATERIAL' if x < 10000 else 'PACKAGING_MATERIAL', base_unit=q.mass_unit) for x in range(15000)], batch_size=500)
                Product.objects.bulk_create([Product(company=q.company, code=f'QA{x}', name=f'QA product {x}', sales_uom=q.unit_count, created_by=q.superuser) for x in range(4000)], batch_size=500)
                from apps.products.views import ProductListCreateView
                from django.test.utils import CaptureQueriesContext
                with connection.cursor() as cur:
                    for table in ['catalog_material', 'products_product']:
                        cur.execute('ANALYZE ' + table)
                        cur.execute('EXPLAIN (ANALYZE,FORMAT JSON) SELECT id FROM ' + table + " WHERE upper(name) LIKE '%9999%' OR upper(code) LIKE '%9999%'")
                        p = cur.fetchone()[0][0]
                        print(table, p['Plan']['Node Type'], p['Execution Time'])
                from apps.catalog.views import MaterialDetailView
                for view, kw in [
                    (ProductListCreateView, dict(company_id=q.company.id)),
                    (MaterialListCreateView, {}),
                    (MaterialDetailView, dict(material_id=Material.objects.get(code="QA9999").pk)),
                ]:
                    with CaptureQueriesContext(connection) as queries:
                        print(view.__name__, req(view, q.superuser, kw))
                    print('queries', len(queries))
                    for n in [10, 25, 50, 100]:
                        counts, mean, percentiles, throughput = race(n, lambda j: req(view, q.superuser, kw))
                        print(n, counts, mean, percentiles, throughput)
                        assert counts == {200: n}
            else:
                raise ValueError(mode)
            raise SystemExit(0)
        from django.test.runner import DiscoverRunner

        class Evidence(unittest.TextTestResult):

            def startTest(self, t):
                super().startTest(t)
                if self.testsRun % 100 == 0:
                    print('progress', self.testsRun, len(self.failures), len(self.errors))

            def addFailure(self, t, e):
                super().addFailure(t, e)
                print('FAIL', t.id(), e[0].__name__, str(e[1])[:120].encode('ascii', 'replace').decode())

            def addError(self, t, e):
                super().addError(t, e)
                print('ERROR', t.id(), e[0].__name__, str(e[1])[:120].encode('ascii', 'replace').decode())

        class Suite(DiscoverRunner):

            def run_suite(self, suite, **kwargs):
                print('discovered', suite.countTestCases())
                result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0, resultclass=Evidence).run(suite)
                print('FINAL', result.testsRun, len(result.failures), len(result.errors), len(result.skipped))
                return result
        runner = Suite(verbosity=0, interactive=False)
        raise SystemExit(bool(runner.run_tests(sys.argv[2:] or ['tests'])))
    finally:
        if 'connections' in locals():
            connections.close_all()
        run('pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop')
