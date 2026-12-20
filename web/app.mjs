import {comparisonLink,safeLink,formatBytes,filterItems,validateCatalogue,csv,transferTime,orderItems} from './model.mjs?v=shelf';
const $=id=>document.getElementById(id);
const pageSize=12;
let catalogue=null,visible=[],limit=pageSize,selected='';
function text(tag,value,className) {
  const e=document.createElement(tag);
  e.textContent=value;
  if(className)e.className=className;
  return e;
}
function link(label,url,className) {
  const a=text('a',label,className);
  a.href=safeLink(url)||'#';
  a.rel='noopener noreferrer';
  a.referrerPolicy='no-referrer';
  return a;
}
function card(item) {
  const a=text('article','','card');
  const torrent=item.download_kind==='torrent';
  const method=text('span',torrent?'Torrent':'Direct file','method');
  method.dataset.type=item.download_kind;
  a.append(method,text('div',item.kind+' · '+item.provider,'kind'),text('h2',item.title),text('p',item.description,'description'));
  if(item.related_url)a.append(link(item.related_label+' →',item.related_url,'related'));
  const comparison=comparisonLink(item,$('speed').value);
  if(comparison)a.append(link('Compare this image, packages and support in Distro Pilot →',comparison,'related'));
  const d=text('div','','details');
  d.append(text('p',formatBytes(item.size_bytes)+' · '+(torrent?(item.file_count??'?')+' payload file(s)':'selected file')));
  const time=transferTime(item.size_bytes,Number($('speed').value));
  if(time)d.append(text('p','Ideal transfer time · '+time,'duration'));
  if(item.record_file_count>1)d.append(text('p','Whole record · '+item.record_file_count+' files · '+formatBytes(item.record_size_bytes)));
  const lic=text('p','Rights · ');
  lic.append(link(item.license_label,item.license_url));
  d.append(lic);
  if(item.kind==='Canadian culture'){
    d.append(link('Preview or choose one file at Internet Archive',item.source_url));
    d.append(text('p','Check local rights for each file. Peers can see your IP and your client may upload. The check covers torrent metadata only.'));
  }
  const state={available:'Download link responded',unavailable:'Download unavailable',unverified:'Download not verified'}[item.availability];
  d.append(text('p',[state,new Date(item.checked_at).toLocaleString(),item.error||(item.http_status?'HTTP '+item.http_status:'')].filter(Boolean).join(' · '),'availability '+item.availability));
  if(item.download_name)d.append(text('p','Selected file · '+item.download_name));
  if(item.infohash||item.checksums.length) {
    const detail=document.createElement('details');
    detail.append(text('summary','Hashes and verification'));
    if(item.infohash)detail.append(text('p','Torrent metadata infohash'),text('p',item.infohash,'hash'));
    for(const c of item.checksums)detail.append(text('p',c.file+' · '+c.algorithm),text('p',c.value,'hash'));
    if(safeLink(item.checksum_url))detail.append(link('Publisher’s verification metadata',item.checksum_url));
    if(torrent)detail.append(link('Inspect a saved .torrent locally in Torrent Lens','https://coolcode.ca/torrentlens/','source'));
    d.append(detail);
  }
  const permalink=text('a','Link to this record','source');
  permalink.href='#item='+encodeURIComponent(item.id)+($('speed').value?'&speed='+$('speed').value:'');
  const action=torrent?'Download .torrent':item.kind==='Canadian data'?'Open publisher '+(item.download_name.endsWith('.zip')?'ZIP':'CSV'):'Open selected data file';
  a.append(d,link(action,item.download_url,'download'),link('View original source',item.source_url,'source'),permalink);
  return a;
}
function render() {
  if(!catalogue)return;
  const query=$('query').value.trim();
  const items=selected?catalogue.items.filter(i=>i.id===selected):catalogue.items;
  visible=orderItems(filterItems(items,{query,method:$('method').value,kind:$('kind').value,provider:$('provider').value,availableOnly:$('available').checked,maxGB:$('max-size').value}),$('order').value);
  $('timing').hidden=!$('speed').value;
  $('count').textContent=visible.length+' of '+catalogue.items.length+' downloads · '+visible.filter(i=>i.availability==='available').length+' responded at last check';
  $('results').replaceChildren(...visible.slice(0,limit).map(card));
  $('more').hidden=visible.length<=limit;
  $('more').textContent='Show '+Math.min(pageSize,Math.max(0,visible.length-limit))+' more';
  if(!visible.length)$('results').append(text('p',selected?'This record is absent from the latest edition. Reset filters to browse current releases.':'No matches. Try fewer search words, a larger size limit or another collection.','empty'));
  $('archive-search').href='https://archive.org/advancedsearch.php'+(query?'?q='+encodeURIComponent(query):'');
  $('zenodo-search').href='https://zenodo.org/search'+(query?'?q='+encodeURIComponent(query):'');
  for(const button of $('shortcuts').children)button.setAttribute('aria-pressed',String(!selected&&button.dataset.kind===$('kind').value));
}
function reset() {
  for(const id of ['query','kind','method','provider','max-size','order'])$(id).value='';
  $('available').checked=false;
  selected='';
  limit=pageSize;
}
function fromLink() {
  reset();
  const params=new URLSearchParams(location.hash.slice(1));
  $('kind').value=params.get('kind')||'';
  selected=params.get('item')||'';
  if(params.has('speed'))$('speed').value=params.get('speed');
  render();
  if(selected)$('count').scrollIntoView({block:'center'});
  else if(params.has('kind'))$('shortcuts').scrollIntoView();
  else if(location.hash==='#canada')$('canada').scrollIntoView();
}
function clearLink() {
  selected='';
  if(location.hash)history.replaceState(null,'',location.pathname+location.search);
}
for(const id of ['query','kind','method','provider','available','max-size','order','speed'])$(id).addEventListener('input',()=>{
  if(!['order','speed'].includes(id)){clearLink();limit=pageSize;}
  if(id==='speed' && selected)history.replaceState(null,'','#item='+encodeURIComponent(selected)+'&speed='+$('speed').value);
  render();
});
$('reset').addEventListener('click',()=>{clearLink();reset();$('speed').value='';render();});
$('more').addEventListener('click',()=>{
  const next=limit;
  limit+=pageSize;
  render();
  const first=$('results').children[next];
  if(first){first.tabIndex=-1;first.focus();}
});
$('export').addEventListener('click',()=>{
  const blob=new Blob([csv(visible)],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');
  a.href=url;a.download='openseed-downloads.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
try {
  const response=await fetch('./data/catalogue.json');
  if(!response.ok)throw new Error('The saved catalogue could not be loaded.');
  catalogue=validateCatalogue(await response.json());
  for(const [id,key] of [['kind','kind'],['provider','provider']]){
    for(const value of [...new Set(catalogue.items.map(i=>i[key]))].sort())$(id).append(new Option(value,value));
  }
  for(const kind of new Set(['',...orderItems(catalogue.items).map(i=>i.kind)])){
    const count=catalogue.items.filter(i=>!kind||i.kind===kind).length;
    const b=text('button',(kind||'All')+' · '+count);
    b.dataset.kind=kind;
    b.onclick=()=>{clearLink();reset();$('kind').value=kind;render();};
    $('shortcuts').append(b);
  }
  const age=(Date.now()-Date.parse(catalogue.checked_at))/86400000;
  $('status').textContent=catalogue.items.length+' downloads · last full catalogue check '+new Date(catalogue.checked_at).toLocaleString()+' · scheduled daily'+(age>3?' · This catalogue is older than expected. Check dates before downloading.':'');
  addEventListener('hashchange',fromLink);
  fromLink();
} catch(error) {
  $('status').textContent=error.message+' Original-source links below remain available.';
  $('export').disabled=true;
}
