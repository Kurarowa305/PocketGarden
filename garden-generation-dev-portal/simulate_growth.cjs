const fs = require('node:fs');
const {simulate, simulateGrowth} = require('./web/growth-engine.js');
const input = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const result = input.growthRule === 'habit-steps-v1'
  ? simulateGrowth(input.config, input.seed)
  : simulate(input.config, input.ranks, input.seed);
fs.writeFileSync(process.argv[3], JSON.stringify(result));
