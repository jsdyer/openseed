import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import{filterItems,formatBytes,safeLink,validateCatalogue,csv}from '../web/model.mjs';
const data=JSON.parse(fs.readFileSync(new URL('../web/data/catalogue.json',import.meta.url)));
test('real catalogue has valid identities, links and dated checks',()=>{validateCatalogue(data);assert.ok(data.items.some(i=>i.kind==='Linux'));assert.ok(data.items.some(i=>i.kind==='Research data'));assert.ok(data.items.some(i=>i.kind==='Archive media'));});
test('search and filters compose without changing input',()=>{const original=JSON.stringify(data);const rows=filterItems(data.items,{query:'debian amd64',kind:'Linux',availableOnly:true});assert.ok(rows.length);assert.ok(rows.every(x=>x.title.includes('amd64')));assert.equal(JSON.stringify(data),original);});
test('unknown size excluded only when size limit applies',()=>{const a={title:'New collection',kind:'Other',provider:'Extra',description:'Fresh source',availability:'available',size_bytes:null};assert.equal(filterItems([a],{query:'fresh'}).length,1);assert.equal(filterItems([a],{maxGB:'2'}).length,0);});
test('expand beyond starter catalogue',()=>{const row={...data.items[0],id:'future',title:'A newly added open collection',provider:'New source'};assert.equal(filterItems([...data.items,row],{provider:'New source'}).length,1);validateCatalogue({...data,items:[...data.items,row]});});
test('reject duplicate IDs and unsafe links',()=>{assert.throws(()=>validateCatalogue({...data,items:[data.items[0],data.items[0]]}));assert.equal(safeLink('javascript:alert(1)'),null);assert.equal(safeLink('https://name:pass@example.org/'),null);});
test('availability errors remain discoverable',()=>{const row={...data.items[0],availability:'unavailable',http_status:404};assert.equal(filterItems([row],{}).length,1);assert.equal(filterItems([row],{availableOnly:true}).length,0);});
test('sizes and CSV correctly escaped',()=>{assert.equal(formatBytes(1000000000),'1 GB');assert.equal(formatBytes(null),'Size not published');assert.match(csv([{...data.items[0],title:'=1+1'}]),/"'=1\+1"/);assert.match(csv([{...data.items[0],title:'A "quoted" title'}]),/A ""quoted"" title/);});
import {transferTime,orderItems} from '../web/model.mjs';
test('ideal time uses decimal bits and omits unknown sizes',()=>{
 assert.equal(transferTime(7000,0.056),'1 second');
 assert.equal(transferTime(750000000,100),'1 minute');
 assert.equal(transferTime(null,100),'');
});
test('unknown sizes sort last in either direction',()=>{
 const rows=[{size_bytes:null},{size_bytes:0},{size_bytes:2}];
 assert.deepEqual(orderItems(rows,'small').map(r=>r.size_bytes),[0,2,null]);
 assert.deepEqual(orderItems(rows,'large').map(r=>r.size_bytes),[2,0,null]);
});

test('download type narrows the collection without changing the source list',()=>{
  const direct={kind:'Research data',download_kind:'file',size_bytes:300};
  const torrent={kind:'Research data',download_kind:'torrent',size_bytes:400};
  const rows=[direct,torrent,{kind:'Other',download_kind:'file'}];
  assert.deepEqual(filterItems(rows,{method:'file',kind:'Research data'}),[direct]);
  assert.deepEqual(filterItems(rows,{method:'torrent'}),[torrent]);
  assert.deepEqual(filterItems(rows,{method:'torrent',maxGB:'0'}),[]);
  assert.equal(filterItems(rows,{}).length,3);
});
