const content = document.querySelector('#content');
const sheet = document.querySelector('#sheet');
const panel = document.querySelector('#sheetContent');
const prefix = 'habitGarden.v1.';
let mode = sessionStorage.getItem(prefix+'mode') || 'personal';
const blank = () => ({habits:[], logs:[]});
const read = () => JSON.parse(localStorage.getItem(prefix+mode) || 'null') || blank();
let state = read(), tab = 'home', lastDay, selected, month, toastTimer;
function dayKey(d = new Date()) {
  const pad = n => String(n).padStart(2,'0');
  return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
}
function localDate(key) { return new Date(key+'T12:00:00'); }
const label = key => localDate(key).toLocaleDateString('ja-JP',{month:'long',day:'numeric',weekday:'short'});
const escapeText = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function save() {
  localStorage.setItem(prefix+mode,JSON.stringify(state));
  if (mode==='personal' && window.GardenDevice) GardenDevice.update(state.logs.length);
}
function toast(text) {
  clearTimeout(toastTimer);
  const box = document.querySelector('#message');
  box.textContent = text;
  toastTimer = setTimeout(()=>box.textContent='',2200);
}
function dialog(html) {
  panel.innerHTML = html;
  if(!sheet.open) sheet.showModal();
}
function summary(logs) {
  const counts = new Map();
  logs.forEach(entry=>counts.set(entry.id,(counts.get(entry.id)||0)+1));
  return [...counts].map(([id,count])=>'<div class="summary"><span>'+escapeText(state.habits.find(h=>h.id===id).name)+'</span><span>'+count+' 回</span></div>').join('');
}
function scene(number,stage) {
  const bars = Array.from({length:7},(_,i)=>'<b class="'+(i<stage?'on':'')+'"></b>').join('');
  return '<figure class="scene"><img src="garden'+stage+'.webp" alt="成長段階'+stage+'の庭"><figcaption><div class="line"><h2>第'+number+'の庭</h2><span>'+stage+' / 7 回</span></div><div class="segments">'+bars+'</div><div class="sub">'+(stage===7?'この庭が完成しました':'あと'+(7-stage)+'回の達成で完成')+'</div></figcaption></figure>';
}
function home() {
  const today = dayKey(), n = state.logs.length, stage=n%7;
  const rows = state.habits.map(h=>{
    const done=state.logs.some(e=>e.id===h.id && e.day===today);
    return '<button class="habit" data-log="'+h.id+'" '+(done?'disabled':'')+'><span class="tick">'+(done?'✓':'')+'</span><span>'+escapeText(h.name)+'</span></button>';
  }).join('');
  return '<p class="date">'+label(today)+'</p><div class="line"><h1>今日の習慣</h1><button class="quiet" data-add>＋ 習慣を追加</button></div><div class="list">'+(rows||'<p class="empty">続けたい習慣をひとつ登録しましょう。</p>')+'</div>'+scene(Math.floor(n/7)+1,stage)+(stage?'<h3>この庭を育てた習慣</h3>'+summary(state.logs.slice(n-stage)):'');
}
function calendar() {
  const start=new Date(month.getFullYear(),month.getMonth(),1);
  const days=new Date(month.getFullYear(),month.getMonth()+1,0).getDate();
  const used=new Set(state.logs.map(e=>e.day));
  let cells=Array(start.getDay()).fill('<span></span>').join('');
  for(let i=1;i<=days;i++) {
    const key=dayKey(new Date(month.getFullYear(),month.getMonth(),i));
    cells+='<button aria-label="'+label(key)+(used.has(key)?' 記録あり':'')+'" class="day '+(used.has(key)?'has ':'')+(key===selected?'sel':'')+'" data-day="'+key+'">'+i+'</button>';
  }
  const logs=state.logs.filter(e=>e.day===selected);
  return '<h1>カレンダー</h1><div class="month"><button data-month="-1" aria-label="前の月">‹</button><h2>'+start.getFullYear()+'年 '+(start.getMonth()+1)+'月</h2><button data-month="1" aria-label="次の月">›</button></div><div class="grid">'+[...'日月火水木金土'].map(s=>'<span class="weekday">'+s+'</span>').join('')+cells+'</div><div class="history"><h2>'+label(selected)+'の記録</h2>'+(logs.length?summary(logs):'<p class="sub">この日の記録はありません。</p>')+'</div>';
}
function library() {
  const count=Math.floor(state.logs.length/7);
  let cards='';
  for(let i=count;i>=1;i--) {
    const end=state.logs[i*7-1];
    cards+='<button class="album" data-garden="'+i+'"><img src="garden7.webp" alt="完成した庭"><div><h2>第'+i+'の庭</h2><small>'+end.day+' 完成 · 7回の達成</small></div></button>';
  }
  return '<h1>ライブラリ</h1><p class="sub">完成した庭　'+count+' 件</p>'+(cards||'<p class="empty">7回の達成で、最初の庭がここに残ります。</p>');
}
function render() {
  lastDay=dayKey();
  content.innerHTML=(mode==='sample'?'<p class="sandbox">試用データで体験中</p>':'')+({home,calendar,library}[tab])();
  document.querySelectorAll('[data-tab]').forEach(b=>b.setAttribute('aria-current',b.dataset.tab===tab?'page':'false'));
}
function changeTab(name) { tab=name; render(); window.scrollTo(0,0); }
function showGarden(i,completed) {
  const records=state.logs.slice((i-1)*7,i*7);
  dialog('<h2>'+(completed?'庭が完成しました':'完成した庭')+'</h2>'+scene(i,7)+'<p class="sub">'+records[0].day+' 〜 '+records[6].day+'</p><h3>この庭を育てた習慣</h3>'+summary(records)+(completed?'<button class="action" id="nextGarden">次の庭へ</button>':''));
  if(completed) document.querySelector('#nextGarden').onclick=()=>sheet.close();
}
function record(id) {
  const day=dayKey();
  if(state.logs.some(e=>e.day===day && e.id===id)) return;
  state.logs.push({day,id}); save(); render();
  if(state.logs.length%7===0) showGarden(state.logs.length/7,true);
  else toast('記録しました。庭が一段階育ちました');
}
function addHabit() {
  dialog('<h2>習慣を追加</h2><form id="newHabit"><label for="name">習慣の名前</label><input id="name" required maxlength="45" placeholder="例：英語を一言、声に出す"><button class="action">登録する</button></form>');
  const field=document.querySelector('#name'); field.focus();
  document.querySelector('#newHabit').onsubmit=e=>{
    e.preventDefault(); const name=field.value.trim();
    if(!name || state.habits.some(h=>h.name===name)){toast('別の習慣名を入力してください');return;}
    state.habits.push({id:state.habits.length+1,name}); save(); sheet.close();render();
  };
}
content.onclick=e=>{
  const b=e.target.closest('button'); if(!b)return;
  if(b.hasAttribute('data-add'))addHabit();
  if(b.dataset.log)record(Number(b.dataset.log));
  if(b.dataset.garden)showGarden(Number(b.dataset.garden),false);
  if(b.dataset.day){selected=b.dataset.day;render();}
  if(b.dataset.month){month=new Date(month.getFullYear(),month.getMonth()+Number(b.dataset.month),1);selected=dayKey(month);render();}
};
document.querySelector('nav').onclick=e=>{const b=e.target.closest('[data-tab]');if(b)changeTab(b.dataset.tab);};
document.querySelector('#close').onclick=()=>sheet.close();
document.querySelector('#demo').onclick=()=>{
  dialog('<h2>試用データ</h2><p>自分の記録を保ったまま、再開や庭の完成を試せます。</p><h3>ウィジェットのプレビュー</h3>'+scene(Math.floor(state.logs.length/7)+1,state.logs.length%7)+'<div class="demo-options"><button class="quiet" data-case="return">数日ぶりに再開</button><button class="quiet" data-case="finish">あと1回で庭が完成</button><button class="quiet" data-case="personal">自分の記録に戻る</button></div>');
  panel.querySelectorAll('[data-case]').forEach(b=>b.onclick=()=>{
    const sample=b.dataset.case; mode=sample==='personal'?'personal':'sample';sessionStorage.setItem(prefix+'mode',mode);
    if(mode==='personal')state=read();
    else {
      state={habits:[{id:1,name:'英語を一言、声に出す'},{id:2,name:'本を読む'}],logs:[]};
      const count=sample==='finish'?6:3;
      for(let i=0;i<count;i++){const d=new Date();d.setDate(d.getDate()-count+i-(sample==='return'?4:0));state.logs.push({id:1+i%2,day:dayKey(d)});}
      save();
    }
    selected=dayKey();month=localDate(selected);sheet.close();changeTab('home');
  });
};
window.goBack=()=>{if(sheet.open){sheet.close();return true;}if(tab!=='home'){changeTab('home');return true;}return false;};
window.refreshDay=()=>{if(dayKey()!==lastDay){selected=dayKey();month=localDate(selected);render();}};
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshDay();});
setInterval(refreshDay,30000);
selected=dayKey(); month=localDate(selected);render();
