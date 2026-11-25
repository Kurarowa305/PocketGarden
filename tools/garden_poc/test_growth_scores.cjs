const assert=require('node:assert/strict');
const data=require('./growth-plants.json');
const {simulate}=require('../../docs/garden-poc/growth-engine.js');
const ranks=rank=>Array(7).fill(rank);
assert.deepEqual(data.planting,{gussuri:52,suyasuya:40,missing:40});
assert.deepEqual(data.scores,{gussuri:6,suyasuya:4,missing:4});
for(let seed=0;seed<100;seed++){
 const high=simulate({...data,individualVariation:false},ranks('gussuri'),seed);
 assert(high.days[7].plants.every(p=>p.stage===p.thresholds.length-1));
 const low=simulate(data,ranks('suyasuya'),seed);
 const missing=simulate(data,ranks('missing'),seed);
 assert.deepEqual(low.days.map(d=>d.plants),missing.days.map(d=>d.plants));
 assert.deepEqual(low.days.map(d=>d.newPlants),[0,40,40,40,35,0,0,0]);
 assert.equal(low.days[7].plants.find(p=>p.plantedDay===1).points,24);
 assert.deepEqual(low,simulate(data,ranks('suyasuya'),seed));
}
assert.throws(()=>simulate(data,ranks('S'),42));
console.log('100 seeds: standard gussuri completes; suyasuya and missing match; variation deterministic; old ranks rejected.');
