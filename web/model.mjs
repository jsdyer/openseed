export function safeLink(value){try{const u=new URL(value);return u.protocol==='https:'&&!u.username&&!u.password?u.href:null;}catch{return null;}}
export function formatBytes(value){if(!Number.isFinite(value)||value<0)return 'Size not published';if(value===0)return '0 B';const units=['B','kB','MB','GB','TB','PB'];const power=Math.min(Math.floor(Math.log(value)/Math.log(1000)),units.length-1);return `${new Intl.NumberFormat('en-CA',{maximumSignificantDigits:4}).format(value/1000**power)} ${units[power]}`;}
export function filterItems(items,{query='',method='',kind='',provider='',availableOnly=false,maxGB=''}={}){const words=query.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean);const limit=maxGB===''?Infinity:Number(maxGB)*1e9;return items.filter(i=>(!method||i.download_kind===method)&&(!kind||i.kind===kind)&&(!provider||i.provider===provider)&&(!availableOnly||i.availability==='available')&&(maxGB===''||Number.isFinite(i.size_bytes)&&i.size_bytes<=limit)&&words.every(w=>[i.title,i.description,i.provider,i.license_label,i.download_name,i.related_label,i.id].join(' ').toLocaleLowerCase().includes(w)));}
export function validateCatalogue(data){if(data?.schema!=='openseed.v1'||!Number.isFinite(Date.parse(data.checked_at))||!Array.isArray(data.items)||!data.items.length||!Array.isArray(data.sources))throw new Error('The catalogue format is not valid.');const ids=new Set();for(const item of data.items){if(typeof item.id!=='string'||ids.has(item.id)||typeof item.title!=='string'||(item.related_url&&!safeLink(item.related_url))||!safeLink(item.source_url)||!safeLink(item.download_url)||!safeLink(item.license_url)||!Number.isFinite(Date.parse(item.checked_at))||!['available','unavailable','unverified'].includes(item.availability)||!['torrent','file'].includes(item.download_kind)||!Array.isArray(item.checksums))throw new Error('A catalogue record is invalid.');ids.add(item.id);}return data;}
export function csv(items){const rows=[['Title','Kind','Provider','Download type','Size bytes','Licence','Source','Download','Availability','Checked UTC','Explore in CoolCode'],...items.map(i=>[i.title,i.kind,i.provider,i.download_kind,i.size_bytes??'',i.license_label,i.source_url,i.download_url,i.availability,i.checked_at,i.related_url])];return rows.map(row=>row.map(v=>'"'+(/^[=+@-]/.test(String(v))?"'"+String(v):String(v)).replaceAll('"','""')+'"').join(',')).join('\r\n');}

export function transferTime(bytes,mbps) {
  if (!Number.isFinite(bytes) || bytes<0 || !Number.isFinite(mbps) || mbps<=0) return '';
  const seconds=bytes*8/(mbps*1e6);
  if (seconds<1) return 'under 1 second';
  const [scale,unit]=seconds>=86400?[86400,'day']:seconds>=3600?[3600,'hour']:seconds>=60?[60,'minute']:[1,'second'];
  const n=Number((seconds/scale).toPrecision(2));
  return n.toLocaleString('en-CA')+' '+unit+(n===1?'':'s');
}

export function orderItems(items,order) {
  return [...items].sort((a,b)=>{
    if (!order) return Number(b.kind==='Canadian data')-Number(a.kind==='Canadian data');
    if (a.size_bytes==null || b.size_bytes==null) return Number(a.size_bytes==null)-Number(b.size_bytes==null);
    return (a.size_bytes-b.size_bytes)*(order==='small'?1:-1);
  });
}

export function comparisonLink(item,speed='') {
  if(item.kind!=='Linux')return '';
  const query=new URLSearchParams({a:item.id});
  if(speed)query.set('speed',speed);
  return 'https://coolcode.ca/distropilot/records/install-images/?'+query;
}
