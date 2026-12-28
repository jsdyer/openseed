import importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('refresh',ROOT/'scripts/refresh.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
def encode(v):
 if isinstance(v,bytes):return str(len(v)).encode()+b':'+v
 if isinstance(v,int):return b'i'+str(v).encode()+b'e'
 if isinstance(v,list):return b'l'+b''.join(encode(x)for x in v)+b'e'
 return b'd'+b''.join(encode(k)+encode(v[k])for k in sorted(v))+b'e'
class RefreshTests(unittest.TestCase):
 @patch.object(r.time,'sleep')
 def test_metadata_get_retries_once_on_transient_reads_only(self,sleep):
  url='https://zenodo.org/api/records/'
  ok=(b'{"hits":[]}',200,'application/json')
  for error in (TimeoutError(),r.URLError(ConnectionResetError()),r.IncompleteRead(b'{'),r.HTTPError(url,500,'internal',{},None),r.HTTPError(url,503,'unavailable',{},None)):
   with patch.object(r,'request',side_effect=[error,ok]) as get:
    self.assertEqual(r.json_get(url),{'hits':[]})
    self.assertEqual(get.call_count,2)
    self.assertTrue(all(call.args==(url,) for call in get.call_args_list))
  with patch.object(r,'request',side_effect=TimeoutError()) as get:
   with self.assertRaises(TimeoutError):r.json_get(url)
   self.assertEqual(get.call_count,2)
  for failure in (r.HTTPError(url,403,'denied',{},None),r.HTTPError(url,429,'quota',{},None),
                  r.HTTPError(url,500,'wait',{'Retry-After':'60'},None),r.HTTPError(url,503,'wait',{'Retry-After':'120'},None),r.URLError('refused'),
                  (b'broken JSON',200,'application/json'),ValueError('oversize')):
   with patch.object(r,'request',side_effect=[failure,ok]) as get:
    with self.assertRaises((r.URLError,ValueError)):r.json_get(url)
    self.assertEqual(get.call_count,1)
  self.assertEqual(sleep.call_count,6)
 @patch.object(r.time,'sleep')
 def test_persistent_server_error_preserves_failure(self,sleep):
  url='https://zenodo.org/api/records?q=Canada'
  with patch.object(r,'request',side_effect=r.HTTPError(url,500,'internal',{},None)) as get:
   with self.assertRaises(r.HTTPError) as exc:r.json_get(url)
   self.assertEqual(exc.exception.code,500)
   self.assertEqual(get.call_count,2)
  sleep.assert_called_once_with(2)
 def test_zenodo_queries_use_direct_api_and_keep_ranking(self):
  config={'queries':['bird migration'],'rows':12}
  with patch.object(r,'json_get',return_value={'hits':{'hits':[]}}) as get:
   self.assertEqual(r.zenodo_items(config,12,'now'),[])
   get.assert_called_once_with('https://zenodo.org/api/records?q=bird+migration&size=12&sort=mostdownloaded')
 def test_culture_requires_reviewed_edition_and_mark(self):
  pick=dict(title='Reviewed',description='A Canadian postcard')
  item=dict(title='Reviewed',license_url='https://creativecommons.org/publicdomain/mark/1.0/')
  self.assertEqual(r.culture_pick(item,pick)['kind'],'Canadian culture')
  for changed in [None,dict(item,title='Replacement'),dict(item,license_url='https://creativecommons.org/licenses/by/4.0/')]:
   with self.assertRaises(ValueError):r.culture_pick(changed,pick)
 def test_torrent_sizes_and_infohash(self):
  info={b'name':b'linux.iso',b'length':1024,b'piece length':256,b'pieces':b'a'*80};raw=encode({b'info':info});data=r.torrent_metadata(raw)
  import hashlib
  self.assertEqual(data['size_bytes'],1024);self.assertEqual(data['infohash'],hashlib.sha1(encode(info)).hexdigest())
 def test_multifile_and_malformed(self):
  raw=encode({b'info':{b'name':b'film',b'files':[{b'path':[b'a.mp4'],b'length':12},{b'path':[b'b.txt'],b'length':3}]}})
  self.assertEqual(r.torrent_metadata(raw)['size_bytes'],15)
  for data in [b'<html>Forbidden</html>',b'd4:info',encode({b'info':{b'length':-1}}),b'l'*40+b'e'*40]:
   with self.assertRaises(ValueError):r.torrent_metadata(data)
 def test_download_404_is_not_reported_as_available(self):
  item={'download_url':'https://archive.org/download/a/a.torrent','download_kind':'torrent'}
  with patch.object(r,'request',side_effect=r.HTTPError(item['download_url'],404,'not found',None,None)):
   self.assertEqual(r.check_download(item)['availability'],'unavailable');self.assertEqual(item['http_status'],404)
 def test_city_art_exports_use_the_same_dataset_as_the_publisher_page(self):
  config=json.loads((ROOT/'config/sources.json').read_text())
  latest={i['id']:i for i in json.loads((ROOT/'web/data/catalogue.json').read_text())['items']}
  for entry in r.canada_items(config['canada'],'test'):
   if entry['id'] in ('ca:calgary','ca:edmonton'):
    host,key=entry['source_url'].split('/d/')
    self.assertEqual(entry['download_url'],f'{host}/api/v3/views/{key}/export.csv')
    self.assertEqual(latest[entry['id']]['download_url'],entry['download_url'])
 def test_wrong_content_is_not_reported_as_csv(self):
  from unittest.mock import MagicMock
  url='https://data.calgary.ca/api/v3/views/2kp2-hsy7/export.csv'
  response=MagicMock(status=200,headers={'Content-Type':'application/json'},url=url)
  response.read.return_value=b'{"error":true}'
  item=dict(download_url=url,download_name='export.csv',source_id='canada')
  with patch.object(r.OPENER,'open') as get:
   get.return_value.__enter__.return_value=response
   self.assertEqual(r.check_download(item)['availability'],'unverified')
 def test_partial_download_uses_full_size_and_rejects_false_zip(self):
  from unittest.mock import MagicMock
  response=MagicMock(status=206,headers={'Content-Range':'bytes 0-63/12000'})
  response.url='https://www150.statcan.gc.ca/example.zip'
  response.read.return_value=b'PK'+b'0'*62
  item=dict(download_url=response.url,download_name='example.zip',source_id='canada')
  with patch.object(r.OPENER,'open') as get:
   get.return_value.__enter__.return_value=response
   self.assertEqual(r.check_download(item)['size_bytes'],12000)
   response.read.assert_called_once_with(64)
   response.read.return_value=b'error'
   self.assertEqual(r.check_download(item)['availability'],'unverified')
 def test_html_download_is_rejected(self):
  with patch.object(r,'request',return_value=(b'<html>',200,'text/html')):
   self.assertEqual(r.check_download({'download_url':'https://zenodo.org/x','download_kind':'file'})['availability'],'unverified')
 def test_source_hosts_and_https_only(self):
  self.assertEqual(r.safe_url('https://releases.ubuntu.com/'),'https://releases.ubuntu.com/')
  for u in ['http://archive.org/','https://archive.org.attacker.test/','https://user:pass@archive.org/','https://127.0.0.1/','https://archive.org:444/','file:///etc/passwd']:
   with self.assertRaises(ValueError):r.safe_url(u)
 def test_open_licenses_only(self):
  prefixes=['https://creativecommons.org/licenses/by/']
  self.assertTrue(r.open_license('http://creativecommons.org/licenses/by/4.0/',prefixes))
  self.assertFalse(r.open_license('https://creativecommons.org/licenses/by-nc/4.0/',prefixes))
 def test_duplicate_listing_links_are_deduplicated_and_checksum_matches(self):
  source={'id':'test','name':'Test','index':'https://releases.ubuntu.com/test/','source_url':'https://ubuntu.com/','license_url':'https://ubuntu.com/legal','license_label':'packages'}
  with patch.object(r,'request',side_effect=[(b'<a href="x.iso.torrent">a</a><a href="x.iso.torrent">b</a>',200,'text/html'),(b'a'*64+b' *x.iso\n',200,'text/plain')]):
   rows=r.linux_items(source,12,'2026-11-25T12:00:00Z');self.assertEqual(len(rows),1);self.assertEqual(rows[0]['checksums'][0]['file'],'x.iso')
 def test_source_failure_does_not_overwrite_saved_catalogue(self):
  before=(ROOT/'web/data/catalogue.json').read_bytes();config=json.loads((ROOT/'config/sources.json').read_text())
  with patch.object(r,'linux_items',side_effect=RuntimeError('offline')),patch.object(r,'archive_item',return_value=None),patch.object(r,'zenodo_items',return_value=[]):
   with self.assertRaises(RuntimeError):r.collect(config,'2026-11-25T12:00:00Z')
  self.assertEqual((ROOT/'web/data/catalogue.json').read_bytes(),before)
if __name__=='__main__':unittest.main()
