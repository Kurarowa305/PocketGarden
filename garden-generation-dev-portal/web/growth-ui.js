(async function () {
  'use strict';

  const form = document.querySelector('#growth-form');
  if (form) {
    const params = new URLSearchParams(location.search);
    const theme = params.get('theme');
    if (theme && Object.hasOwn(GardenThemes, theme)) form.elements.theme.value = theme;
    if (params.has('layoutSeed')) form.elements.layoutSeed.value = params.get('layoutSeed');
    const button = form.querySelector('button[type="submit"]');
    const status = document.querySelector('#status');
    if (location.protocol === 'file:') {
      button.disabled = true;
      status.textContent = '庭を生成するには、serve.py を起動して http://127.0.0.1:8765/generate を開いてください。';
    }
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (button.disabled || !form.reportValidity()) return;
      const fields = new FormData(form);
      const theme = fields.get('theme');
      const selection = {
        theme,
        version: GardenThemes[theme].version,
        layoutSeed: Number(fields.get('layoutSeed')),
        seed: Number(fields.get('seed'))
      };
      button.disabled = true;
      status.textContent = '庭を生成しています。';
      try {
        const response = await fetch('/growth-results', {
          method: 'POST', headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(selection)
        });
        const created = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(created.error || '生成を開始できませんでした。もう一度試してください。');
        location.assign(created.url);
      } catch (error) {
        status.textContent = error.message;
        button.disabled = false;
      }
    });
    return;
  }

  const saved = document.querySelector('#saved-result');
  if (!saved) return;
  const input = JSON.parse(saved.textContent);
  const data = input.config;
  const viewer = document.querySelector('#viewer');
  const download = document.querySelector('#download');
  download.hidden = true;
  if (input.renderMode !== 'blender') {
    viewer.innerHTML = '<p>この旧結果は画像合成方式で作成されました。<a href="/generate">新しい庭を生成する</a></p>';
    return;
  }

  const legacy = input.growthRule !== 'habit-steps-v1';
  const suffix = legacy ? '日目' : 'ステップ目';
  const rankLabel = rank => data.labels?.[rank] || (rank === 'missing' ? '未記録' : '旧評価 ' + rank);
  const mode = legacy ? '旧方式 ／ 評価 ' + input.ranks.map(rankLabel).join(' → ') : '習慣の達成で育つ庭';
  document.querySelector('#saved-input').textContent =
    `${data.theme} ／ 配置シード ${input.layoutSeed ?? 0} ／ 成長シード ${input.seed} ／ ${mode}`;
  const base = location.pathname.replace(/\/$/, '');
  const species = new Map(data.plants.map(plant => [plant.id, plant]));

  viewer.innerHTML = '<p role="status" id="render-progress">レンダリング状況を確認しています。</p>';
  const progress = document.querySelector('#render-progress');

  async function waitForRender() {
    try {
      const response = await fetch(base + '/status', {cache:'no-store'});
      if (!response.ok) throw new Error('レンダリング状況を取得できません。ページを再読み込みしてください。');
      const state = await response.json();
      progress.textContent = state.message;
      if (state.state === 'complete') await displayRenderedGarden();
      else if (state.state === 'failed') viewer.insertAdjacentHTML('beforeend', '<p><a href="/generate">生成をやり直す</a></p>');
      else setTimeout(waitForRender, 1500);
    } catch (error) {
      progress.textContent = error.message;
    }
  }

  async function displayRenderedGarden() {
    const response = await fetch(base + '/simulation.json');
    if (!response.ok) throw new Error('成長記録を取得できません。');
    const result = await response.json();
    const label = legacy ? '表示する日' : '成長ステップ';
    const legacyHeaders = legacy ? '<th scope="col">累積ポイント</th><th scope="col">次の到達値</th>' : '';
    viewer.innerHTML = `
      <div class="day-controls">
        <button type="button" id="play">順に見る</button>
        <label for="day">${label}</label><input type="range" id="day" min="0" max="7" step="1" value="7">
        <output id="day-label" for="day"></output>
      </div>
      <img class="garden" id="garden" width="1024" height="1024" alt="">
      <p class="summary" id="day-summary" aria-live="polite"></p>
      <p><a id="render-download" target="_blank" rel="noopener">原寸画像を開く</a> · <a href="${base}/garden.blend" download>7${suffix}のBlenderシーンを取得</a></p>
      <details><summary>植栽単位ごとの成長記録</summary><div class="table-wrap state-table"><table>
        <thead><tr><th scope="col">個体</th><th scope="col">植物</th><th scope="col">${legacy ? '植え付け日' : '植え付けステップ'}</th><th scope="col">成長段階</th>${legacyHeaders}</tr></thead>
        <tbody id="plant-states"></tbody>
      </table></div></details>`;
    const slider = document.querySelector('#day');
    const play = document.querySelector('#play');
    const image = document.querySelector('#garden');
    let timer = null;

    function show(dayNumber) {
      const day = result.days[dayNumber];
      const planted = day.plants.filter(plant => plant.stage >= 0);
      const mature = planted.filter(plant => plant.stage === species.get(plant.species).stages.length - 1).length;
      const label = dayNumber + suffix;
      const summary = [
        '新しく植えた数 ' + day.newPlants, '段階が進んだ数 ' + day.advanced,
        '植栽済み ' + planted.length, '最終段階 ' + mature + ' / ' + day.plants.length
      ];
      if (day.rank) summary.unshift(rankLabel(day.rank));
      if (!legacy && dayNumber === 7 && mature === day.plants.length) summary.unshift('庭が完成');
      image.src = base + '/day-' + dayNumber + '.png';
      image.alt = label + 'の庭';
      document.querySelector('#render-download').href = image.src;
      document.querySelector('#day-label').value = label;
      document.querySelector('#day-summary').textContent = summary.join(' ／ ');
      const rows = day.plants.map(plant => {
        const type = species.get(plant.species);
        const next = plant.thresholds[plant.stage + 1];
        const row = document.createElement('tr');
        const fields = [
          plant.id, type.name,
          plant.plantedDay === null ? '未植栽' : plant.plantedDay + suffix,
          plant.stage < 0 ? '未植栽' : `${plant.stage + 1} / ${type.stages.length} ${type.stages[plant.stage]}`
        ];
        if (legacy) fields.push(plant.points, plant.stage < 0 ? '植え付け待ち' : next ?? '最終段階');
        for (const field of fields) row.insertCell().textContent = field;
        return row;
      });
      document.querySelector('#plant-states').replaceChildren(...rows);
    }
    function stop() {
      clearInterval(timer);
      timer = null;
      play.textContent = '順に見る';
    }

    slider.addEventListener('input', () => {
      stop();
      show(Number(slider.value));
    });
    play.addEventListener('click', () => {
      if (timer) {
        stop();
        return;
      }
      slider.value = '0';
      show(0);
      play.textContent = '停止';
      timer = setInterval(() => {
        slider.stepUp();
        show(Number(slider.value));
        if (slider.value === '7') stop();
      }, 1100);
    });
    download.hidden = false;
    download.addEventListener('click', () => {
      const link = document.createElement('a');
      link.href = base + '/simulation.json';
      link.download = input.theme + '-growth.json';
      link.click();
    });
    show(7);
  }
  await waitForRender();
})();
