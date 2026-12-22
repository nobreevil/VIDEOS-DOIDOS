// Copia os episodios do GitHub para a pasta VIDEOS DOIDOS no Drive.
// Rode "instalar" uma vez: copia tudo agora e depois confere de hora em hora.
const PASTA = '1Wlv9p7-SBIfXmrSoopd7chOfntKHOWPW';
const BASES = ['claude/busy-wozniak-os9n9m', 'main'].map(b => 'https://raw.githubusercontent.com/nobreevil/videos-doidos/refs/heads/' + b + '/');

function instalar() {
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'copiar').forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('copiar').timeBased().everyHours(1).create();
  copiar();
}

function copiar() {
  const trava = LockService.getScriptLock();
  if (!trava.tryLock(1000)) return;
  try {
    const pasta = DriveApp.getFolderById(PASTA);
    for (const base of BASES) {
      const r = UrlFetchApp.fetch(base + 'drive/episodios.json', { muteHttpExceptions: true });
      if (r.getResponseCode() !== 200) continue;
      for (const ep of JSON.parse(r.getContentText('UTF-8'))) {
        if (pasta.getFilesByName(ep.nome).hasNext()) continue;
        const v = UrlFetchApp.fetch(base + ep.arquivo, { muteHttpExceptions: true });
        if (v.getResponseCode() !== 200) { console.log('Falhou: ' + ep.nome); continue; }
        pasta.createFile(v.getBlob().setContentType('video/mp4').setName(ep.nome));
        console.log('Copiado: ' + ep.nome);
      }
      return;
    }
    console.log('Nao achei a lista de episodios no GitHub.');
  } finally { trava.releaseLock(); }
}
