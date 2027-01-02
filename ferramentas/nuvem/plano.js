// le pedido.json e diz ao GitHub quantas maquinas usar
const p=JSON.parse(require('fs').readFileSync(__dirname+'/pedido.json'));
console.log('partes='+JSON.stringify([...Array(p.maquinas||18).keys()]));console.log('pasta='+p.pasta);console.log('modo='+(p.modo||'video'));
