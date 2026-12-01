const fs = require('node:fs');
const {simulateGrowth} = require('./web/growth-engine.js');
const {config, seed} = JSON.parse(fs.readFileSync(0, 'utf8'));
const trial = simulateGrowth(config, seed);
const last = new Map(config.plants.map(p => [p.id, p.stages.length - 1]));
const days = trial.days.map(day => ({
  day: day.day,
  planted: day.plants.filter(p => p.stage >= 0).length,
  mature: day.plants.filter(p => p.stage === last.get(p.species)).length
}));
if (days[7].mature !== config.layout.length) throw new Error('7ステップ目で未完成の植栽があります。');
process.stdout.write(JSON.stringify({count: config.layout.length, days}));
