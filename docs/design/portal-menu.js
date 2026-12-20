// Shared by every portal page, including pages opened directly from disk.
(() => {
  const rail = document.createElement("aside");
  rail.className = "sidebar";
  rail.innerHTML = `
    <nav class="site-menu" aria-label="ポータルメニュー">
      <a href="index.html">設計ポータル</a>
      <p>UI/UX設計</p>
      <a href="research.html">類似サービス調査</a>
      <a href="persona.html">ペルソナ設計とCJM</a>
      <a href="screens.html">画面情報設計</a>
      <p><a href="index.html#system">システム設計</a></p>
      <a href="architecture.html">全体構成</a>
      <a href="domain-model.html">ドメインモデル</a>
      <a href="data-flow.html">データフロー設計</a>
      <a href="data-model.html">データ設計</a>
    </nav>
    <button class="menu-button" popovertarget="mobile-menu" aria-label="メニューを開く">☰</button>`;

  const nav = rail.querySelector("nav");
  const page = location.pathname.split("/").pop() || "index.html";
  for (const link of nav.querySelectorAll("a")) {
    if (link.getAttribute("href") === page) link.setAttribute("aria-current", "page");
  }

  const mobile = document.createElement("div");
  mobile.id = "mobile-menu";
  mobile.setAttribute("popover", "");
  mobile.innerHTML = '<button popovertarget="mobile-menu" popovertargetaction="hide">閉じる</button>';
  mobile.append(nav.cloneNode(true));
  document.currentScript.after(rail, mobile);
})();
