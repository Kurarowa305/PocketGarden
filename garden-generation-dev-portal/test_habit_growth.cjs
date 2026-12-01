const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const {simulate, simulateGrowth} = require('./web/growth-engine.js');

const layouts = spawnSync('python3', ['-c', `
import json
from growth_web import THEMES, prepare_theme

layouts = []
for theme, path in THEMES.items():
    seeds = [0, 6, 4294967295]
    if theme == 'cottage':
        seeds.append(746711510)
    for seed in seeds:
        config = prepare_theme(json.loads(path.read_text(encoding='utf-8')), theme, seed, 42)
        layouts.append((theme, seed, config))
print(json.dumps(layouts))
`], {cwd: __dirname, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024});
assert.equal(layouts.status, 0, layouts.stderr || layouts.error?.message);

const regressions = new Map([['cottage', new Set([0, 6, 746711510])], ['spring-rose', new Set([0])]]);
const growthSeeds = [0, ...Array.from({length: 10}, (_, index) => index + 40), 4294967295];
let checked = 0;
for (const [theme, layoutSeed, config] of JSON.parse(layouts.stdout)) {
  const finalStage = new Map(config.plants.map(plant => [plant.id, plant.stages.length - 1]));
  const mature = plant => plant.stage === finalStage.get(plant.species);
  if (regressions.get(theme)?.has(layoutSeed)) {
    const legacy = simulate(config, Array(7).fill('gussuri'), 42);
    assert(legacy.days[7].plants.some(plant => !mature(plant)), `${theme} ${layoutSeed} must reproduce the old problem`);
  }
  const original = simulateGrowth(config, 42);
  assert.deepEqual(original, simulateGrowth(config, 42));
  assert.notDeepEqual(original.days[1].plants.map(p => p.id), simulateGrowth(config, 43).days[1].plants.map(p => p.id));

  for (const seed of growthSeeds) {
    const {days, layout} = simulateGrowth(config, seed);
    assert.equal(days.length, 8);
    assert.deepEqual(days[7].plants.map(plant => plant.id), layout.map(plant => plant.id));
    assert(days[0].plants.every(plant => plant.stage === -1));
    assert(days[3].plants.every(plant => plant.stage >= 0));
    assert(days[7].plants.every(mature), `${theme} ${layoutSeed} ${seed}`);
    for (let step = 1; step < days.length; step++) {
      const day = days[step];
      assert.equal(day.day, step);
      assert.equal(day.plants.length, config.layout.length);
      assert.equal(day.newPlants > 0, step <= 3);
      assert(day.newPlants + day.advanced > 0);
      assert.equal(day.plants.every(mature), step === 7);
      for (const [index, plant] of day.plants.entries()) {
        const previous = days[step - 1].plants[index];
        assert.equal(plant.id, previous.id);
        assert(plant.stage >= previous.stage && plant.stage <= finalStage.get(plant.species));
      }
    }
    const schedules = new Map();
    for (const [index, plant] of days[7].plants.entries()) {
      const key = `${plant.species}:${plant.plantedDay}`;
      if (!schedules.has(key)) schedules.set(key, new Set());
      schedules.get(key).add(days.map(day => day.plants[index].stage).join(','));
    }
    assert([...schedules.values()].some(cohort => cohort.size > 1),
      `${theme} ${layoutSeed} ${seed} should have different growth within a species and planting step`);
    checked++;
  }
}
console.log(`${checked} seed combinations across five themes verified, including four old regression cases.`);
