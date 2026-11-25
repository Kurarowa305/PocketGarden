const fs = require('node:fs');
const {plan, simulate} = require('../../docs/garden-poc/growth-engine.js');
const {config, seed} = JSON.parse(fs.readFileSync(0, 'utf8'));
// Keep the real planting order when removing variation from stage thresholds.
const order = new Map(plan(config, seed).map(slot => [slot.id, slot.order]));
const layout = config.layout.map(slot => ({...slot, order: order.get(slot.id)}));
const baseline = {...config, layout, individualVariation: false};
const trial = simulate(baseline, Array(7).fill('gussuri'), seed);
const last = new Map(config.plants.map(p => [p.id, p.stages.length - 1]));
const days = trial.days.map(day => ({
  day: day.day,
  planted: day.plants.filter(p => p.stage >= 0).length,
  mature: day.plants.filter(p => p.stage === last.get(p.species)).length
}));
if (days[7].mature !== config.layout.length) throw new Error('7日間の標準計算で未完成の株があります。');
process.stdout.write(JSON.stringify({count: config.layout.length, days}));
