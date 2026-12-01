/* Pure deterministic simulation shared by the documentation and generator. */
(function (root) {
  'use strict';
  function randomFor(seed) {
    let value = seed >>> 0;
    return function () {
      value += 0x6D2B79F5;
      let t = Math.imul(value ^ value >>> 15, 1 | value);
      t ^= t + Math.imul(t ^ t >>> 7, 61 | t);
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function plan(data, seed) {
    const random = randomFor(seed);
    const slots = [];
    function add(species, x, y, scale = 1) {
      const plant = data.plants.find(item => item.id === species);
      const factor = data.individualVariation === false ? 1 : .8 + random() * .4;
      const thresholds = [0];
      for (let stage = 1; stage < plant.thresholds.length; stage++) {
        const gap = plant.thresholds[stage] - plant.thresholds[stage - 1];
        thresholds.push(thresholds[stage - 1] + gap * factor * (data.individualVariation === false ? 1 : .85 + random() * .3));
      }
      slots.push({id: `plant-${slots.length + 1}`, species, x, y, scale,
        thresholds: thresholds.map(n => Math.round(n * 100) / 100), order: random()});
    }
    for (const original of data.layout) {
      add(original.species, original.x, original.y, original.scale);
      Object.assign(slots[slots.length - 1], original);
    }
    return slots.sort((a,b) => a.order - b.order);
  }
  function simulate(data, ranks, seed) {
    if (!Array.isArray(ranks) || ranks.length !== 7 || ranks.some(r => !Object.hasOwn(data.scores,r))) {
      throw new Error('7日分の評価を選択してください。');
    }
    if (!Number.isInteger(seed) || seed < 0 || seed > 4294967295) throw new Error('シードは0〜4294967295の整数です。');
    const layout = plan(data, seed);
    const plants = layout.map(slot => ({...slot, plantedDay: null, points: 0, stage: -1}));
    const days = [{day:0, rank:null, newPlants:0, advanced:0, plants:structuredClone(plants)}];
    let credit = 0;
    ranks.forEach((rank,index) => {
      const day = index + 1;
      let advanced = 0;
      for (const plant of plants) {
        if (plant.plantedDay === null) continue;
        const previous = plant.stage;
        plant.points += data.scores[rank];
        plant.stage = plant.thresholds.filter(value => value <= plant.points).length - 1;
        if (plant.stage > previous) advanced++;
      }
      credit += data.planting[rank];
      let newPlants = 0;
      for (const plant of plants) {
        if (credit < 1) break;
        if (plant.plantedDay !== null) continue;
        plant.plantedDay = day;
        plant.stage = 0;
        credit--;
        newPlants++;
      }
      days.push({day,rank,newPlants,advanced,credit,plants:structuredClone(plants)});
    });
    return {version:data.version,theme:data.theme,seed,ranks:[...ranks],layout,days};
  }
  function simulateGrowth(data, seed) {
    if (!Number.isInteger(seed) || seed < 0 || seed > 4294967295) {
      throw new Error('シードは0〜4294967295の整数です。');
    }
    const layout = plan(data, seed);
    if (layout.length < 4) {
      throw new Error('毎ステップ成長する庭には4つ以上の植栽単位が必要です。');
    }

    const schedules = layout.map((slot, index) => ({
      slot,
      plantedDay: 1 + Math.floor(index * 3 / layout.length),
      matureDay: null
    }));
    // Faster plants and earlier plantings tend to finish earlier. Distribute final
    // stages over steps 4–7 so every late step has a visible change for any seed.
    const expectedFinish = ({slot, plantedDay}) => plantedDay + slot.thresholds.at(-1) / 6;
    const byPace = [...schedules].sort((a, b) => expectedFinish(a) - expectedFinish(b));
    byPace.forEach((plant, index) => {
      plant.matureDay = 4 + Math.floor(index * 4 / layout.length);
    });

    const days = [];
    for (let day = 0; day <= 7; day++) {
      let newPlants = 0;
      let advanced = 0;
      const plants = schedules.map(({slot, plantedDay, matureDay}, index) => {
        let stage = -1;
        if (day >= matureDay) {
          stage = slot.thresholds.length - 1;
        } else if (day >= plantedDay) {
          const progress = (day - plantedDay) / (matureDay - plantedDay);
          const target = slot.thresholds.at(-1) * progress;
          stage = slot.thresholds.filter(value => value <= target).length - 1;
        }
        if (day === plantedDay) newPlants++;
        if (day > plantedDay && stage > days[day - 1].plants[index].stage) advanced++;
        return {...slot, plantedDay: day >= plantedDay ? plantedDay : null, matureDay, stage};
      });
      days.push({day, newPlants, advanced, plants});
    }
    return {version:data.version, growthRule:'habit-steps-v1', theme:data.theme, seed, layout, days};
  }

  root.GardenEngine = {plan, simulate, simulateGrowth};
  if (typeof module !== 'undefined') module.exports = root.GardenEngine;
})(globalThis);
