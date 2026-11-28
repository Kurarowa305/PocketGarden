(async function () {
  const current = location.pathname;
  const pagePath = path => ({'/': '/index.html', '/generate': '/generate.html', '/themes/spring-rose': '/spring-rose.html'})[path] ?? path;
  const nav = document.querySelector('.page-sidebar nav');
  nav?.querySelectorAll('a[href="/themes/midsummer-knot"], a[href$="midsummer-knot.html"]').forEach(link => link.remove());
  // Saved result pages may carry the previous navigation markup.
  if (nav && !nav.querySelector('a[href="autumn-border.html"], a[href="/themes/autumn-border"]')) {
    const history = nav.querySelector('#sidebar-results');
    nav.innerHTML = '<p class="sidebar-title">Slumber-Garden</p><p class="sidebar-category">仕組み</p><a href="/seeds.html">配置と成長の仕組み</a><p class="sidebar-category">テーマ</p><a href="/">初夏の英国コテージガーデン</a><a href="/themes/spring-natural">春の英国ナチュラルガーデン</a><a href="/themes/spring-rose">春の英国ローズガーデン</a><a href="/themes/early-summer-white">初夏の英国ホワイトガーデン</a><a href="/themes/autumn-border">秋の英国ボーダーガーデン</a><p class="sidebar-category">試す</p><a href="/generate">生成を試す</a>';
    if (history) nav.append(history);
  }
  // A saved result can already have the other theme links.
  if (nav && !nav.querySelector('a[href="spring-rose.html"], a[href="/themes/spring-rose"]')) {
    const nextTheme = nav.querySelector('a[href="early-summer-white.html"], a[href="/themes/early-summer-white"]');
    if (nextTheme) {
      const link = document.createElement('a');
      link.href = '/themes/spring-rose';
      link.textContent = '春の英国ローズガーデン';
      nextTheme.before(link);
    }
  }
  document.querySelectorAll('.page-sidebar a').forEach(link => {
    if (pagePath(new URL(link.href).pathname) === pagePath(current)) link.setAttribute('aria-current', 'page');
  });
  const list = document.querySelector('#sidebar-results');
  if (!list || location.protocol === 'file:') return;
  try {
    const response = await fetch('/growth-history', {cache:'no-store'});
    if (!response.ok) throw new Error();
    const results = await response.json();
    for (const result of results) {
      const link = document.createElement('a');
      link.href = result.url;
      link.textContent = result.title;
      if (result.url === current) link.setAttribute('aria-current', 'page');
      list.append(link);
    }
  } catch {
    list.textContent = '生成結果の一覧を取得できませんでした。';
  }
})();
