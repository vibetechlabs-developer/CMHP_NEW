"""Build and test a disposable client copy without .env, media or build residue."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import tempfile


def main():
    root = Path(__file__).resolve().parents[2]
    client = root / "frontend-junior"
    with tempfile.TemporaryDirectory(prefix="cmhp_vit_", dir=root) as tmp:
        work = Path(tmp)
        for name in ("src", "public", "node_modules"):
            shutil.copytree(client / name, work / name, ignore=shutil.ignore_patterns(".vite", ".vite-temp"))
        for name in ("package.json", "package-lock.json", "vite.config.js", "index.html"):
            shutil.copy2(client / name, work / name)
        source = hashlib.sha256()
        inputs = [work / name for name in ("package.json", "package-lock.json", "vite.config.js", "index.html")]
        for name in ("src", "public"):
            inputs.extend(path for path in (work / name).rglob("*") if path.is_file())
        for path in sorted(inputs):
            source.update(path.relative_to(work).as_posix().encode() + b"\0")
            source.update(hashlib.sha256(path.read_bytes()).digest())
        print("Input SHA256", source.hexdigest(), flush=True)
        tests = subprocess.run(
            ["node", "node_modules/vitest/vitest.mjs", "run", "--maxWorkers=2",
             "--minWorkers=1", "--pool=threads"], cwd=work, capture_output=True,
        )
        output = tests.stdout.decode(errors="replace")[-650:]
        print(output.encode("ascii", "replace").decode(), flush=True)
        if tests.returncode:
            print(tests.stderr[-2600:].decode(errors="replace").encode("ascii", "replace").decode())
        build = subprocess.run(["node", "node_modules/vite/bin/vite.js", "build"],
                               cwd=work, capture_output=True)
        print("Vitest", tests.returncode, "Vite", build.returncode)
        if not build.returncode:
            output = hashlib.sha256()
            for path in sorted((work / "dist").rglob("*")):
                if path.is_file():
                    output.update(path.relative_to(work / "dist").as_posix().encode() + b"\0")
                    output.update(hashlib.sha256(path.read_bytes()).digest())
            print("Build SHA256", output.hexdigest())
        if build.returncode:
            print(build.stderr[-1300:].decode(errors="replace").encode("ascii", "replace").decode())
        return tests.returncode or build.returncode


if __name__ == "__main__":
    raise SystemExit(main())
