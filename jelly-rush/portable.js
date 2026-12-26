import { build } from 'esbuild'
import { readFile, writeFile, mkdir } from 'node:fs/promises'
const { outputFiles } = await build({
  entryPoints: ['player.js'],
  bundle: true,
  minify: true,
  write: false,
  legalComments: 'inline',
})
const html = await readFile('index.html', 'utf8')
const fonte =
  './node_modules/@fontsource/baloo-2/files/baloo-2-latin-800-normal.woff2'
const fonte64 = (await readFile(fonte)).toString('base64')
const licenca =
  (await readFile('node_modules/@fontsource/baloo-2/LICENSE', 'utf8')) +
  '\n' +
  (await readFile('node_modules/three/LICENSE', 'utf8'))
await mkdir('out', { recursive: true })
await writeFile(
  'out/Jelly-Rush.html',
  html
    .replace(fonte, 'data:font/woff2;base64,' + fonte64)
    .replace(/<script type="importmap">[\s\S]*?<\/script>/, '')
    .replace(
      '<script type="module" src="./player.js"></script>',
      () => '<script>/*' + licenca + '*/\n' + outputFiles[0].text + '</script>',
    ),
)
