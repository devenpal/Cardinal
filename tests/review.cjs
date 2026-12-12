// Exercise the generated page with an in-memory DOM. No browser or npm install needed.
const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
class Element {
  children = []
  style = {}
  value = ''
  append(...nodes) { this.children.push(...nodes) }
  replaceChildren() { this.children = [] }
  setAttribute(k,v) { this[k] = v }
  click() { if (this.onclick) this.onclick() }
}
const elements = {}
const get = id => elements[id] ??= new Element()
get('filter').value = 'All'
const storage = new Map()
let download
const script = fs.readFileSync('out/demo/index.html','utf8').split('<script>')[1].split('</script>')[0]
function load() {
  vm.runInNewContext(script, {
    document:{createElement:()=>new Element(), getElementById:get},
    localStorage:{getItem:k=>storage.get(k), setItem:(k,v)=>storage.set(k,v)},
    URL:{createObjectURL:b=>{download=b}}, Blob, setTimeout:()=>{}
  })
}
load()
assert.equal(get('list').children.length,6)
get('filter').value='Review'
get('filter').onchange()
assert.equal(get('list').children.length,1)
const detail=get('detail')
detail.children.find(n=>n.id==='choices').children[1].click()
detail.children.at(-2).children[0].click()
load()
assert.match(detail.children.at(-1).textContent,/D-103/)
get('export').click()
assert.ok(download.size>20)
detail.children.at(-2).children.at(-1).click()
assert.match(detail.children.at(-1).textContent,/Awaiting/)
get('query').value='none'
get('query').oninput()
assert.equal(get('list').children.length,0)
console.log('Review controls passed')
