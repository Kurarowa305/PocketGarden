const assert=require('node:assert/strict'),fs=require('node:fs');
const {simulate}=require('../../docs/garden-poc/growth-engine.js');
for(const theme of ['white','autumn']){
 const d=JSON.parse(fs.readFileSync(__dirname+'/themes/'+theme+'/growth.json'));
 for(let seed=0;seed<100;seed++){
  const result=simulate({...d,individualVariation:false},Array(7).fill('gussuri'),seed);
  assert(result.days[7].plants.every(p=>p.stage===p.thresholds.length-1));
  for(const p of result.layout){const original=d.layout.find(o=>o.id===p.id);for(const k of ['x','y','z','scale','rotation','objectName'])assert.deepEqual(p[k],original[k]);}
  assert.deepEqual(simulate(d,Array(7).fill('missing'),seed).days.map(x=>x.plants),simulate(d,Array(7).fill('suyasuya'),seed).days.map(x=>x.plants));
 }
 for(const plant of d.plants)for(let stage=0;stage<plant.stages.length;stage++)assert(fs.existsSync(__dirname+'/../../docs/garden-poc/assets/'+theme+'-'+plant.id.replaceAll('_','-')+'-stage-'+stage+'.png'));
 console.log(theme+': fixed original layout, stage images, standard completion and missing-day growth verified for 100 seeds.');
}
