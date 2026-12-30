// Run via Node stdin from the active frontend root. Emit the QA bundle in memory.
import {build} from 'vite'
import react from '@vitejs/plugin-react'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
const entry = resolve('qa-react-entry.jsx').replaceAll('\\', '/')
const result = await build({
  configFile:false, envFile:false, logLevel:'error', publicDir:false,
  define:{'import.meta.env.VITE_API_URL':JSON.stringify('/api'),'process.env.NODE_ENV':JSON.stringify('production')},
  plugins:[{
    name:'qa-react-entry',
    resolveId(id){ if (id.replaceAll('\\', '/') === entry) return entry },
    load(id){ if (id === entry) return readFileSync('../backend/scripts/qa_dispatch.jsx','utf8') },
  }, react()],
  build:{write:false, lib:{entry,formats:['es'],fileName:'dispatch-test'}},
})
const chunks = [result].flat().flatMap(build => build.output).filter(item => item.type === 'chunk')
if (chunks.length !== 1) throw Error('Expected one isolated browser entry')
process.stdout.write(chunks[0].code)
