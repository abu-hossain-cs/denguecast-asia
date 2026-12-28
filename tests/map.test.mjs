import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {lookup,locate,weatherURL,summarise} from '../site/live/core.mjs';
const areas=['MYS','BGD'].flatMap(c=>JSON.parse(fs.readFileSync('site/live/'+c+'.geojson')).features);
test('all interior points, holes and outside',()=>{
 for(const f of areas)assert.equal(lookup(areas,...f.properties.point),f.properties.id);
 for(const [x,y,id] of [[101.6869,3.139,'MY-14'],[101.6964,2.9264,'MY-16'],[90.4125,23.81,'BD-C'],[0,0,null],[103.8,1.3,null]])assert.equal(lookup(areas,x,y),id);
});
test('location never reaches a request',()=>{
 const geo={getCurrentPosition:fn=>fn({coords:{latitude:3.13912345,longitude:101.6869764}})};
 locate(areas,geo,(id)=>{assert.equal(id,'MY-14');const url=weatherURL(areas,id);assert.ok(!url.includes('13912345')&&!url.includes('6869764'))});
 locate(areas,{getCurrentPosition:(_,fail)=>fail({code:1})},(id,key)=>{assert.equal(id,null);assert.equal(key,'denied')});
 locate(areas,{getCurrentPosition:fn=>fn({coords:{latitude:0,longitude:0}})},(id,key)=>assert.equal(key,'outside'));
 assert.throws(()=>weatherURL(areas,'x'));
});
test('fictional weather tests leap month, signs, aggregation, missing days',()=>{
 const a=Array(36).fill(2);
 const sample={current:{time:'2028-03-01T01:00',temperature_2m:5,interval:900,relative_humidity_2m:45,precipitation:1},
 daily:{time:a.map((_,i)=>new Date(Date.UTC(2028,1,i+1)).toISOString().slice(0,10)),temperature_2m_mean:[...a],temperature_2m_max:a,temperature_2m_min:a,relative_humidity_2m_mean:a,precipitation_sum:a}};
 const avg={first:2014,last:2025,months:Array(12).fill([1,10,6])};
 let d=summarise(sample,avg);assert.equal(d.days.length,7);assert.deepEqual(d.anomaly.parts.map(x=>x.delta),[1,48,-4]);
 sample.daily.temperature_2m_mean[0]=null;assert.equal(summarise(sample,avg).anomaly,null);
 sample.daily.precipitation_sum[35]=null;assert.throws(()=>summarise(sample,avg));
});
