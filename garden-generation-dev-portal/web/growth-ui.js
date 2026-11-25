(async function () {
  'use strict';
  const saved = document.querySelector('#saved-result');
  const data = saved ? JSON.parse(saved.textContent).config : GardenData;
  const species = new Map(data.plants.map(p => [p.id,p]));
  const viewer = document.querySelector('#viewer');
  const form = document.querySelector('#growth-form');

  const status = document.querySelector('#status');
  const defaults = Array(7).fill('gussuri');
  const rankLabel = rank => data.labels?.[rank] || (rank === 'missing' ? '未記録（旧設定）' : '旧評価 ' + rank);
  let input = saved ? JSON.parse(saved.textContent) : {ranks:defaults,seed:42};
  let result = GardenEngine.simulate(data,input.ranks,input.seed);
  let currentDay = saved ? 7 : 0;
  let timer = null;
  function tell(message) { if (status) status.textContent = message; }

  if (form) {
    const requestedTheme=new URLSearchParams(location.search).get('theme');
    if (requestedTheme && Object.hasOwn(GardenThemes,requestedTheme)) form.elements.theme.value=requestedTheme;
    const layoutField = form.elements.layoutSeed;
    const requestedLayout = new URLSearchParams(location.search).get('layoutSeed');
    if (requestedLayout !== null) layoutField.value = requestedLayout;
    function updateLayoutField() {
      layoutField.disabled = form.elements.theme.value !== 'cottage';
      layoutField.parentElement.style.display = layoutField.disabled ? 'none' : '';
    }
    form.elements.theme.addEventListener('change', updateLayoutField);
    updateLayoutField();
    const button = form.querySelector('button[type="submit"]');
    if (location.protocol === 'file:') {
      button.disabled = true;
      tell('庭を生成するには、serve.py を起動して http://127.0.0.1:8765/generate を開いてください。');
    }
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (button.disabled || !form.reportValidity()) return;
      const fields = new FormData(form);
      const selectedData = GardenThemes[fields.get('theme')];
      const selection = {theme: fields.get('theme'), version: selectedData.version,
        layoutSeed: Number(fields.get('layoutSeed')),
        seed: Number(fields.get('seed')),
        ranks: Array.from({length:7}, (_, i) => fields.get('day' + (i + 1)))};
      button.disabled = true;
      tell('庭を生成しています。');
      try {
        GardenEngine.simulate(selectedData, selection.ranks, selection.seed);
        const response = await fetch('/growth-results', {
          method: 'POST', headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(selection)
        });
        if (!response.ok) { const error=await response.json().catch(()=>({})); throw new Error(error.error || '生成を開始できませんでした。もう一度試してください。'); }
        const created = await response.json();
        location.assign(created.url);
      } catch (error) {
        tell(error.message);
        button.disabled = false;
      }
    });
    for (const rank of ['gussuri', 'suyasuya']) {
      document.querySelector('#all-' + rank.toLowerCase()).addEventListener('click', () => {
        for (let day = 1; day <= 7; day++) form.elements['day' + day].value = rank;
      });
    }
    return;
  }
  if (!saved) {
    viewer.innerHTML = '<p>「生成を試す」で評価を入力すると、0〜7日目の庭を毎回Blenderでレンダリングします。</p>';
    return;
  }
  if (input.renderMode !== 'blender') {
    viewer.innerHTML = '<p>この旧結果は画像合成方式で作成されたため表示を終了しました。<a href="/generate">Blenderで新しく生成する</a></p>';
    document.querySelector('#download').hidden = true;
    return;
  }
  const base = location.pathname.replace(/\/$/, '');
  document.querySelector('#saved-input').textContent=`${data.theme} ／ ${input.theme === 'cottage' ? '配置シード ' + (input.layoutSeed ?? 0) + ' ／ ' : ''}成長シード ${input.seed} ／ 評価 ${input.ranks.map(rankLabel).join(' → ')} ／ Blenderレンダリング`;
  if (data.completionCheck) {
    const baseline = data.completionCheck;
    const summary = document.createElement('p');
    summary.textContent = '標準計算（全日ぐっすり・個体差なし）では7日目に ' +
      baseline.days[7].mature + ' / ' + baseline.count + ' 単位が完成。以下の画像には実際の記録と個体差を反映しています。';
    document.querySelector('#saved-input').after(summary);
  }
  const download=document.querySelector('#download');download.hidden=true;
  viewer.innerHTML='<p role="status" id="render-progress">レンダリング状況を確認しています。</p>';
  async function waitForRender() {
    try {
      const response=await fetch(base+'/status',{cache:'no-store'});
      if(!response.ok) throw new Error('レンダリング状況を取得できません。ページを再読み込みしてください。');
      const state=await response.json();
      document.querySelector('#render-progress').textContent=state.message;
      if(state.state==='complete') return displayRenderedGarden();
      if(state.state==='failed') {
        viewer.insertAdjacentHTML('beforeend','<p><a href="/generate">生成をやり直す</a></p>');
        return;
      }
      setTimeout(waitForRender,1500);
    } catch(error) {document.querySelector('#render-progress').textContent=error.message;}
  }
  async function displayRenderedGarden() {
    const response=await fetch(base+'/simulation.json');
    if(!response.ok) throw new Error('成長記録を取得できません。');
    result=await response.json();
    viewer.innerHTML=`<div class="day-controls"><button type="button" id="play">順に見る</button><label for="day">表示する日</label><input type="range" id="day" min="0" max="7" step="1" value="7"><output id="day-label"></output></div><img class="garden" id="garden" width="1024" height="1024" alt="Blenderでレンダリングした庭"><p class="summary" id="day-summary" aria-live="polite"></p><p><a id="render-download" download>表示中の日のPNGを取得</a> · <a href="${base}/garden.blend" download>7日目のBlenderシーンを取得</a></p><details><summary>各株の成長記録</summary><div class="table-wrap state-table"><table><thead><tr><th>個体</th><th>植物</th><th>植え付け日</th><th>成長段階</th><th>累積ポイント</th><th>次の到達値</th></tr></thead><tbody id="plant-states"></tbody></table></div></details>`;
    const dayControl=document.querySelector('#day');
    function show() {
      const day=result.days[currentDay];
      const visible=day.plants.filter(p=>p.stage>=0);
      const mature=visible.filter(p=>p.stage===species.get(p.species).stages.length-1).length;
      const rank=day.rank ? rankLabel(day.rank) : '準備';
      const text=`${currentDay}日目・${rank}　新しく植えた数 ${day.newPlants}　段階が進んだ株 ${day.advanced}　植栽済み ${visible.length}　最終段階 ${mature}`;
      const image=document.querySelector('#garden');
      image.src=base+`/day-${currentDay}.png`;image.alt=text+'（Blenderレンダリング）';
      document.querySelector('#render-download').href=image.src;
      document.querySelector('#day-label').textContent=`${currentDay}日目`;
      document.querySelector('#day-summary').textContent=text;
      document.querySelector('#plant-states').innerHTML=day.plants.map(p=>{
        const type=species.get(p.species),next=p.thresholds[p.stage+1];
        return `<tr><td>${p.id}</td><td>${type.name}</td><td>${p.plantedDay===null?'未植栽':p.plantedDay+'日目'}</td><td>${p.stage<0?'未植栽':(p.stage+1)+' / '+type.stages.length+' '+type.stages[p.stage]}</td><td>${p.points}</td><td>${p.stage<0?'植え付け待ち':next===undefined?'最終段階':next}</td></tr>`;
      }).join('');
    }
    function stop(){clearInterval(timer);timer=null;document.querySelector('#play').textContent='順に見る';}
    dayControl.addEventListener('input',()=>{stop();currentDay=Number(dayControl.value);show();});
    document.querySelector('#play').addEventListener('click',()=>{
      if(timer){stop();return;}
      currentDay=0;dayControl.value='0';show();document.querySelector('#play').textContent='停止';
      timer=setInterval(()=>{currentDay++;dayControl.value=String(currentDay);show();if(currentDay===7)stop();},1100);
    });
    download.hidden=false;
    download.addEventListener('click',()=>{const a=document.createElement('a');a.href=base+'/simulation.json';a.download='cottage-growth.json';a.click();});
    show();
  }
  await waitForRender();
})();
