import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
export function servir(porta = 0) {
  const servidor = createServer(async (req, res) => {
    const path = req.url.split('?')[0]
    if (path === '/favicon.ico') {
      res.writeHead(204).end()
      return
    }
    const file = path === '/' ? '/index.html' : path
    if (
      (file !==
        '/node_modules/@fontsource/baloo-2/files/baloo-2-latin-800-normal.woff2' &&
        !/^\/(?:index\.html|out\/Jelly-Rush\.html|[\w-]+\.js|node_modules\/three\/[\w./-]+\.js)$/.test(
          file,
        )) ||
      file.includes('..')
    ) {
      res.writeHead(404).end()
      return
    }
    try {
      const body = await readFile(new URL('.' + file, import.meta.url))
      res
        .writeHead(200, {
          'Content-Type': file.endsWith('woff2')
            ? 'font/woff2'
            : file.endsWith('html')
              ? 'text/html'
              : 'text/javascript',
        })
        .end(body)
    } catch {
      res.writeHead(404).end()
    }
  })
  return new Promise((resolve, reject) => {
    servidor
      .on('error', reject)
      .listen(porta, '127.0.0.1', () => resolve(servidor))
  })
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const s = await servir(Number(process.env.PORT) || 8080)
  console.log('http://127.0.0.1:' + s.address().port)
}
