const content = document.querySelector('#content');
const sheet = document.querySelector('#sheet');
const panel = document.querySelector('#sheetContent');
const prefix = 'habitGarden.v1.';
function freshState() {
  return {habits:[], logs:[], savedGardens:0, tutorialStep:0};
}
let state = JSON.parse(localStorage.getItem(prefix+'personal') || 'null') || freshState();
// Earlier versions archived every complete group of seven automatically.
state.savedGardens ??= Math.floor(state.logs.length/7);
let tab = 'home', lastDay, month, toastTimer, growthTimer;
const themes = {
  cottage: {name:'Early Summer Cottage Garden', label:'初夏のコテージガーデン', image:'garden'},
  rose: {name:'Spring Rose Garden', label:'春のローズガーデン', image:'rose'}
};
function themeKey(number) {
  return state.gardenThemes?.[number] === 'rose' ? 'rose' : 'cottage';
}
function currentGarden() { return state.savedGardens + (state.themePending ? 0 : 1); }
let calendarHabitId = null;
let libraryGarden = null;
let period = '月';
let chartOpen = false, growing = false;
function today() {
  const date = new Date();
  date.setDate(date.getDate() + (state.dayOffset || 0));
  return date;
}
function dayKey(d = today()) {
  const pad = n => String(n).padStart(2,'0');
  return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
}
function localDate(key) { return new Date(key+'T12:00:00'); }
const label = key => localDate(key).toLocaleDateString('ja-JP',{month:'long',day:'numeric',weekday:'short'});
const escapeText = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// A calendar check and a garden step can be undone independently.
function gardenSteps() { return state.logs.filter(entry=>!entry.stepReversed); }
function gardenStage() { return gardenSteps().length-(currentGarden()-1)*7; }
function save() {
  localStorage.setItem(prefix+'personal',JSON.stringify(state));
  if (window.GardenDevice) GardenDevice.update(gardenStage(), themeKey(currentGarden()));
}
function toast(text) {
  clearTimeout(toastTimer);
  const box = document.querySelector('#message');
  box.textContent = text;
  toastTimer = setTimeout(()=>box.textContent='',2200);
}
function dialog(html) {
  panel.onchange=null;
  panel.innerHTML = html;
  if(!sheet.open) sheet.showModal();
}
function contributions(logs) {
  const counts = new Map();
  logs.forEach(entry=>counts.set(entry.id,(counts.get(entry.id)||0)+1));
  return [...counts].map(([id,count])=>({name:state.habits.find(h=>h.id===id).name,count}));
}
function summary(logs) {
  return contributions(logs).map(({name,count})=>'<div class="summary"><span>'+escapeText(name)+'</span><span>'+count+' 回</span></div>').join('');
}
function scene(number,stage,overlay='') {
  const bars = Array.from({length:7},(_,i)=>'<b class="'+(i<stage?'on':'')+'"></b>').join('');
  return '<div class="scene"><img src="'+themes[themeKey(number)].image+stage+'.webp" alt="第'+number+'の庭">'+overlay+(stage===7?'':'<div class="segments"  role="img" aria-label="7段階のうち'+stage+'段階">'+bars+'</div>')+'</div>';
}
function shareButton(number,stage) {
  return '<button class="download-link" data-share="'+number+'" data-stage="'+stage+'"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg>シェア</button>';
}
function shareGarden(number,stage) {
  const asset=themes[themeKey(number)].image+stage+'.webp';
  const filename='Slumber-Garden-'+number+'-'+themeKey(number)+'-'+stage+'.webp';
  if(window.GardenDevice) {
    GardenDevice.shareImage(asset,filename);
  }else{
    const link=document.createElement('a');
    link.href=asset; link.download=filename; link.click();
  }
}
document.addEventListener('click',event=>{
  const button=event.target.closest('[data-share]');
  if(button)shareGarden(Number(button.dataset.share),Number(button.dataset.stage));
});
function gardenCard() {
  const number=currentGarden(), stage=gardenStage();
  const icon='<span class="chart-icon" aria-hidden="true"><i></i><i></i><i></i></span>';
  let overlay='<span class="garden-theme" lang="en">'+themes[themeKey(number)].name+'</span>'+icon+'<span class="step-label">'+stage+'/7steps</span>';
  if(growing && stage===7) overlay+='<span class="petals" aria-hidden="true">'+Array.from({length:14},(_,i)=>'<i style="--x:'+((i*29)%95)+'%;--delay:'+((i%5)*0.08)+'s"></i>').join('')+'</span>';
  else if (growing) overlay+='<span class="growth" role="status">成長中…</span>';
  else if (chartOpen) {
    const bars=contributions(gardenSteps().slice((number-1)*7)).map(({name,count})=>
      '<span class="chart-row"><span>'+escapeText(name)+'</span><strong>'+count+' 回</strong><i style="width:'+count/7*100+'%"></i></span>').join('');
    overlay+='<span class="chart"><b>この庭を育てた習慣</b>'+(bars || '<span>この庭の達成記録はまだありません。</span>')+'</span>';
  }
  return '<button class="garden-card" data-current aria-expanded="'+chartOpen+'" aria-label="この庭を育てた習慣、グラフを'+(chartOpen?'閉じる':'開く')+'">'+scene(number,stage,overlay)+'</button>'+shareButton(number,stage);
}
function home() {
  const date=dayKey();
  const active=state.habits.filter(h=>!h.deleted);
  const rows=active.filter(h=>!h.hidden).map(h=>{
    const done=state.logs.some(e=>e.id===h.id && e.day===date && !e.undone);
    return '<div class="habit-row"><button class="habit" aria-pressed="'+done+'" data-log="'+h.id+'" '+(done||growing?'disabled':'')+'><span class="tick">'+(done?'✓':'')+'</span><span>'+escapeText(h.name)+'</span></button><button class="more" data-undo-menu="'+h.id+'" aria-label="'+escapeText(h.name)+'のメニュー">⋮</button></div>';
  }).join('');
  const settings=active.length?'<button class="visibility-link" data-visibility aria-label="ホームに表示する習慣を設定"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M1 5h5m4 0h5M1 11h8m4 0h2"/><circle cx="8" cy="5" r="2"/><circle cx="11" cy="11" r="2"/></svg>表示設定</button>':'';
  const hint=active.length?'表示する習慣を選んでください。':'「習慣」タブで習慣を登録できます。';
  const habits='<section><div class="line"><h2>習慣</h2>'+settings+'</div><p class="date">'+label(date)+'</p><div class="list">'+(rows||'<p class="sub">'+hint+'</p>')+'</div></section>';
  return habits+((active.length||state.logs.length)?'<section class="garden-section"><h2>庭の様子</h2>'+gardenCard()+(gardenStage()===7?'<button class="action" data-save-garden>'+ (state.themePending?'次の庭を選ぶ':'庭を保存')+'</button>':'')+'</section>':'');
}
function habits() {
  if(calendarHabitId!==null) return calendar();
  const rows=state.habits.filter(h=>!h.deleted).map(h=>
    '<div class="habit-row"><button class="habit calendar-link" data-calendar-habit="'+h.id+'"><span>'+escapeText(h.name)+'</span></button><button class="more" data-more="'+h.id+'" aria-label="'+escapeText(h.name)+'のメニュー">⋮</button></div>').join('');
  return '<div class="list">'+rows+'</div><button class="add" data-add>＋ 習慣を追加</button>';
}
function visibility() {
  const options=state.habits.filter(h=>!h.deleted).map(h=>
    '<label class="visibility-option"><input type="checkbox" value="'+h.id+'" '+(h.hidden?'':'checked')+'>'+escapeText(h.name)+'</label>').join('');
  dialog('<h2>ホームに表示する習慣</h2>'+options);
  panel.onchange=e=>{
    const h=state.habits.find(h=>h.id===Number(e.target.value));
    if(h && e.target.type==='checkbox'){ h.hidden=!e.target.checked; save(); render(); }
  };
}
function dateGrid(first,count,used) {
  const days=[...'日月火水木金土'].map(s=>'<span class="weekday">'+s+'</span>');
  days.push(...Array(first.getDay()).fill('<span></span>'));
  for(let i=0;i<count;i++){
    const d=new Date(first.getFullYear(),first.getMonth(),first.getDate()+i);
    const done=used.has(dayKey(d));
    days.push('<span class="day'+(done?' has':'')+'">'+d.getDate()+(done?'<span class="sr-only"> 達成</span>':'')+'</span>');
  }
  return '<div class="grid">'+days.join('')+'</div>';
}
function calendar() {
  const habit=state.habits.find(h=>h.id===calendarHabitId);
  const used=new Set(state.logs.filter(e=>e.id===habit.id && !e.undone).map(e=>e.day));
  const year=month.getFullYear(), m=month.getMonth();
  const monthGrid=i=>dateGrid(new Date(year,i,1),new Date(year,i+1,0).getDate(),used);
  let heading,body;
  if(period==='年'){
    heading=year+'年';
    body='<div class="year-grid">'+Array.from({length:12},(_,i)=>'<section><h3>'+(i+1)+'月</h3>'+monthGrid(i)+'</section>').join('')+'</div>';
  }else if(period==='週'){
    const first=new Date(year,m,month.getDate()-month.getDay());
    const end=new Date(year,m,month.getDate()-month.getDay()+6);
    heading=first.toLocaleDateString('ja-JP')+' 〜 '+end.toLocaleDateString('ja-JP');
    body=dateGrid(first,7,used);
  }else{
    heading=year+'年 '+(m+1)+'月'; body=monthGrid(m);
  }
  const switches=[...'週月年'].map(v=>'<button data-period="'+v+'" aria-pressed="'+(v===period)+'">'+v+'</button>').join('');
  return '<div class="periods">'+switches+'</div><div class="month"><button data-shift="-1" aria-label="前の'+period+'">‹</button><h2>'+heading+'</h2><button data-shift="1" aria-label="次の'+period+'">›</button></div>'+body;
}
function library() {
  if(libraryGarden!==null) {
    const i=libraryGarden, theme=themes[themeKey(i)], records=gardenSteps().slice((i-1)*7,i*7);
    return '<div class="scene"><img src="'+theme.image+'7.webp" alt="完成した第'+i+'の庭"></div>'+shareButton(i,7)+'<p>'+records[6].day+' 完成</p><h2>この庭を育てた習慣</h2>'+summary(records);
  }
  const count=state.savedGardens;
  let cards='';
  for(let i=count;i>=1;i--) {
    const end=gardenSteps()[i*7-1];
    cards+='<button class="album" data-garden="'+i+'"><img src="'+themes[themeKey(i)].image+'7.webp" alt="第'+i+'の庭"><span class="album-label"><strong lang="en">'+themes[themeKey(i)].name+'</strong><span>'+end.day+' 完成</span></span></button>';
  }
  return '<p class="sub">完成した庭　'+count+' 件</p>'+(cards?'<div class="albums">'+cards+'</div>':'<p class="empty">7回の達成で、最初の庭がここに残ります。</p>');
}
function render() {
  lastDay=dayKey();
  closePopup();
  const tutorialActive=state.tutorialStep!=null;
  const detail=libraryGarden!==null || calendarHabitId!==null || tab==='menu';
  const titles={home:'Slumber Garden', habits:'習慣', library:'過去の庭', menu:'メニュー'};
  let title=titles[tab];
  if(calendarHabitId!==null)title=state.habits.find(h=>h.id===calendarHabitId).name;
  if(libraryGarden!==null)title=themes[themeKey(libraryGarden)].name;
  document.querySelector('.wordmark').textContent=tutorialActive?'Slumber Garden':title;
  const trigger=document.querySelector('#menu');
  trigger.hidden=tutorialActive || (!detail && tab!=='home');
  trigger.textContent=detail?'‹':'☰';
  trigger.setAttribute('aria-label',detail?'戻る':'メニューを開く');
  document.querySelector('nav').hidden=tutorialActive || detail;
  content.innerHTML=tutorialActive?tutorial():({home,habits,library,menu}[tab])();
  document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-current',b.dataset.tab===tab?'page':'false'));
}
function changeTab(name) { libraryGarden=null; calendarHabitId=null; chartOpen=false; tab=name; render(); window.scrollTo(0,0); }
function openCompletion() {
  const i=state.savedGardens;
  const records=gardenSteps().slice((i-1)*7,i*7);
  const choices=themeChoices('次の庭のテーマ',themeKey(i+1))+'<button class="action" id="nextGarden">このテーマで始める</button>';
  dialog('<h2>庭が完成しました</h2><p>'+themes[themeKey(i)].name+'</p>'+scene(i,7)+'<p>'+records[6].day+' 完成</p><h2>この庭を育てた習慣</h2>'+summary(records)+choices);
  panel.querySelector('#nextGarden').onclick=()=>{
    state.gardenThemes=state.gardenThemes || {};
    state.gardenThemes[state.savedGardens+1]=panel.querySelector('input[name="theme"]:checked').value;
    state.themePending=false; save(); sheet.close(); changeTab('home');
  };
}
function record(id) {
  const day=dayKey();
  if(growing || state.logs.some(e=>e.day===day && e.id===id && !e.undone)) return;
  if(gardenStage()===7){toast(state.themePending?'次の庭を選んでください':'完成した庭を保存してください');return;}
  state.logs.push({day,id});
  save(); chartOpen=false; growing=true; render();
  content.querySelector('.garden-card').scrollIntoView({block:'nearest',behavior:'smooth'});
  growthTimer=setTimeout(()=>{growing=false; if(tab==='home')render();},2000);
}
function themeChoices(legend,selected) {
  return '<fieldset class="theme-choices"><legend>'+legend+'</legend>'+Object.entries(themes).map(([key,theme])=>
    '<label><input type="radio" name="theme" value="'+key+'" '+(key===selected?'checked':'')+'>'+theme.label+'</label>'
  ).join('')+'</fieldset>';
}
const starterHabits=['英語を一言、声に出す','本を読む','ストレッチをする','手帳を開く'];
// An unfinished tutorial from v0.14 has a page number but no selected habit.
if(state.tutorialStep!=null && !state.starterHabit)state.tutorialStep=0;
function tutorial() {
  const first=state.tutorialStep===0;
  const options=first?'<fieldset class="starter-list"><legend>続けたい習慣</legend>'+starterHabits.map(name=>
    '<label><input type="radio" name="starterHabit" value="'+name+'" '+(!state.customSelected && name===state.starterHabit?'checked':'')+'>'+name+'</label>').join('')+'<label><input type="radio" name="starterHabit" value="custom" '+(state.customSelected?'checked':'')+'>自由入力</label><input id="customHabit" type="text" aria-label="自由入力の習慣名" maxlength="45" placeholder="例：朝に水を飲む" value="'+escapeText(state.customDraft || '')+'"></fieldset>':themeChoices('庭のテーマ',state.starterTheme);
  const ready=first?state.starterHabit:state.starterTheme;
  return '<section class="tutorial"><p class="sub">'+(first?'1':'2')+' / 2</p><h1>'+(first?'最初の習慣を選ぶ':'最初の庭を選ぶ')+'</h1><p>'+(first?'ホームで達成を記録したい習慣を選ぶか、自由に入力してください。':'「'+escapeText(state.starterHabit)+'」の達成を7回記録すると、選んだ庭が完成します。')+'</p>'+options+'<button class="action" data-tutorial '+(ready?'':'disabled')+'>'+(first?'庭のテーマを選ぶ':'この庭で始める')+'</button>'+(!first?'<button class="add" data-tutorial-back>習慣を選び直す</button>':'')+'</section>';
}
content.addEventListener('change',event=>{
  if(state.tutorialStep==null)return;
  const {name,value}=event.target;
  if(name==='starterHabit'){
    state.customSelected=value==='custom';
    state.starterHabit=state.customSelected?(state.customDraft || '').trim():value;
    if(state.customSelected)content.querySelector('#customHabit').focus();
  }
  else if(name==='theme' && Object.hasOwnProperty.call(themes,value))state.starterTheme=value;
  else return;
  save();
  content.querySelector('[data-tutorial]').disabled=!(state.tutorialStep===0?state.starterHabit:state.starterTheme);
});
content.addEventListener('input',event=>{
  if(event.target.id!=='customHabit')return;
  state.customDraft=event.target.value;
  state.customSelected=true;
  state.starterHabit=state.customDraft.trim();
  content.querySelector('[value="custom"]').checked=true;
  content.querySelector('[data-tutorial]').disabled=!state.starterHabit;
  localStorage.setItem(prefix+'personal',JSON.stringify(state));
});
let popup=null, opener=null;
function closePopup(){
  if(!popup)return;
  popup.remove(); popup=null; opener=null;
}
function openPopup(anchor, html){
  closePopup(); opener=anchor;
  popup=document.createElement('div'); popup.className='card-popup';
  popup.innerHTML=html; document.body.append(popup);
  const r=anchor.getBoundingClientRect(), size=popup.getBoundingClientRect();
  popup.style.left=Math.max(6,r.right-size.width)+'px';
  popup.style.top=(r.bottom+size.height+6<innerHeight?r.bottom+3:Math.max(4,r.top-size.height-3))+'px';
  return popup;
}
document.addEventListener('pointerdown',e=>{if(popup && !popup.contains(e.target) && !opener.contains(e.target))closePopup();});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && popup){opener.focus();closePopup();}});
window.addEventListener('scroll',closePopup);
window.addEventListener('resize',closePopup);
function addHabit() {
  dialog('<h2>習慣を追加</h2><form id="newHabit"><label for="name">習慣の名前</label><input id="name" required maxlength="45" placeholder="例：英語を一言、声に出す"><button class="action">登録する</button></form>');
  const field=document.querySelector('#name'); field.focus();
  document.querySelector('#newHabit').onsubmit=e=>{
    e.preventDefault(); const name=field.value.trim();
    if(!name || state.habits.some(h=>!h.deleted && h.name===name)){toast('別の習慣名を入力してください');return;}
    state.habits.push({id:state.habits.length+1,name}); save(); sheet.close();render();
  };
}
content.onclick=e=>{
  const b=e.target.closest('button'); if(!b)return;
  if(b.hasAttribute('data-next')) {
    state.dayOffset=(state.dayOffset || 0)+1;
    save(); month=today(); render();
  }
  if(b.hasAttribute('data-current') && !growing) {
    chartOpen=!chartOpen; render();
    content.querySelector('[data-current]').focus({preventScroll:true});
  }
  if(b.dataset.undoMenu) {
    const habit=state.habits.find(h=>h.id===Number(b.dataset.undoMenu));
    const log=state.logs.find(e=>e.id===habit.id && e.day===dayKey() && !e.undone);
    if(opener===b){closePopup();return;}
    const box=openPopup(b,'<button class="quiet" data-undo '+(log?'':'disabled')+'>取り消し</button>');
    box.querySelector('[data-undo]').onclick=()=>{
      const currentSteps=gardenSteps().slice(state.savedGardens*7);
      const step=currentSteps.includes(log)?log:currentSteps[currentSteps.length-1];
      if(step)step.stepReversed=true;
      log.undone=true;
      clearTimeout(growthTimer); growing=false; save(); render();
    };
  }
  if(b.dataset.more) {
    const habit=state.habits.find(h=>h.id===Number(b.dataset.more));
    if(opener===b){closePopup();return;}
    const box=openPopup(b,'<button class="quiet" data-edit>編集</button><button class="quiet remove">削除</button>');
    box.querySelector('[data-edit]').onclick=()=>{
      closePopup();
      // Restore the previous row if another habit was being edited.
      render();
      const row=content.querySelector('[data-more="'+habit.id+'"]').closest('.habit-row');
      row.innerHTML='<form class="rename"><input aria-label="習慣名" required maxlength="45"><button class="quiet">保存</button><button class="quiet" type="button">キャンセル</button></form>';
      const form=row.querySelector('form'), input=form.querySelector('input');
      input.value=habit.name; input.focus(); input.select();
      form.querySelector('[type=button]').onclick=render;
      form.onsubmit=event=>{
        event.preventDefault();
        const name=input.value.trim();
        if(!name || state.habits.some(h=>h.id!==habit.id && !h.deleted && h.name===name)){toast('別の習慣名を入力してください');return;}
        habit.name=name; save(); render();
      };
    };
    box.querySelector('.remove').onclick=()=>{
      closePopup();
      dialog('<h2>「'+escapeText(habit.name)+'」を削除しますか？</h2><p>これまでに庭を育てた記録は残ります。</p><div class="menu-actions"><button class="quiet" data-cancel>キャンセル</button><button class="quiet remove" data-delete>削除する</button></div>');
      panel.querySelector('[data-cancel]').onclick=()=>sheet.close();
      panel.querySelector('[data-delete]').onclick=()=>{habit.deleted=true; save(); sheet.close(); render();};
    };
  }
  if(b.hasAttribute('data-add'))addHabit();
  if(b.dataset.log)record(Number(b.dataset.log));
  if(b.hasAttribute('data-save-garden') && gardenStage()===7){
    clearTimeout(growthTimer); growing=false;
    if(!state.themePending){state.savedGardens++; state.themePending=true; save();}
    render(); openCompletion();
  }
  if(b.hasAttribute('data-tutorial-back')){state.tutorialStep=0;save();render();}
  if(b.hasAttribute('data-tutorial')){
    if(!state.starterHabit?.trim() || state.starterHabit.length>45)return;
    if(state.tutorialStep===0)state.tutorialStep=1;
    else if(state.tutorialStep===1 && themes[state.starterTheme]){
      state.habits.push({id:state.habits.length+1,name:state.starterHabit});
      state.gardenThemes={1:state.starterTheme};
      delete state.customDraft; delete state.customSelected; delete state.starterTheme; delete state.starterHabit; delete state.tutorialStep;
      tab='home';
    }
    save();render();
  }
  if(b.hasAttribute('data-reset')){
    dialog('<h2>データをリセットしますか？</h2><p>習慣、達成記録、完成した庭をすべて消去します。</p><button class="action" id="confirmReset">リセットする</button>');
    panel.querySelector('#confirmReset').onclick=()=>{
      clearTimeout(growthTimer);clearTimeout(toastTimer);growing=false;
      document.querySelector('#message').textContent='';
      localStorage.removeItem(prefix+'sample');sessionStorage.removeItem(prefix+'mode');
      state=freshState();month=today();save();sheet.close();changeTab('home');
    };
  }
  if(b.dataset.garden){libraryGarden=Number(b.dataset.garden);render();window.scrollTo(0,0);}
  if(b.dataset.calendarHabit) {
    period='月'; calendarHabitId=Number(b.dataset.calendarHabit);
    month=today(); render(); window.scrollTo(0,0);
  }
  if(b.hasAttribute('data-visibility'))visibility();
  if(b.dataset.period){period=b.dataset.period; render();}
  if(b.dataset.shift){
    const delta=Number(b.dataset.shift);
    if(period==='週') month.setDate(month.getDate()+7*delta);
    else if(period==='月') month=new Date(month.getFullYear(),month.getMonth()+delta,1);
    else month=new Date(month.getFullYear()+delta,month.getMonth(),1);
    render();
  }
};
document.querySelector('nav').onclick=e=>{const b=e.target.closest('[data-tab]');if(b)changeTab(b.dataset.tab);};
document.querySelector('#close').onclick=()=>sheet.close();
function menu() {
  return '<section><h2>ウィジェット</h2><details><summary>ウィジェットの置き方</summary><p>Androidのホーム画面の空いている場所を長押しし、「ウィジェット」から Slumber Garden を選んで配置します。</p></details></section><section><h2>データ管理</h2><div class="menu-actions"><button class="quiet" disabled>バックアップ</button><button class="quiet" disabled>端末移行</button></div></section><section class="debug"><h2>デバッグ</h2><p>アプリ内の日付　'+dayKey()+'</p><button class="quiet" data-next>次の日に進める</button> <button class="quiet" data-reset>リセット</button></section>';
}
document.querySelector('#menu').onclick=()=>{
  if(tab==='menu' || calendarHabitId!==null || libraryGarden!==null) { goBack(); return; }
  changeTab('menu');
};
window.goBack=()=>{if(popup){closePopup();return true;}if(state.tutorialStep!=null){if(state.tutorialStep>0){state.tutorialStep--;save();render();return true;}return false;}if(sheet.open){sheet.close();return true;}if(libraryGarden!==null){changeTab('library');return true;}if(tab==='habits' && calendarHabitId!==null){changeTab('habits');return true;}if(tab!=='home'){changeTab('home');return true;}return false;};
window.refreshDay=()=>{if(dayKey()!==lastDay){month=today();render();}};
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshDay();});
setInterval(refreshDay,30000);
month=today();render();
