import test from 'node:test';
import assert from 'node:assert/strict';
import {comparisonLink} from '../web/model.mjs';

test('Linux comparison carries arbitrary public IDs safely and only the selected speed',()=>{
  const item={kind:'Linux',id:'future:one&two#3'};
  const url=new URL(comparisonLink(item,'3000'));
  assert.equal(url.pathname,'/distropilot/records/install-images/');
  assert.deepEqual(Object.fromEntries(url.searchParams),{a:item.id,speed:'3000'});
  assert.equal(new URL(comparisonLink(item)).searchParams.has('speed'),false);
  assert.equal(comparisonLink({...item,kind:'Canadian data'}),'');
});
