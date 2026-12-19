(() => {
  let active;
  let note;
  let closeTimer;

  const cards = document.querySelectorAll("details.sequence");
  function revealCard(hash) {
    const card = document.getElementById(hash.slice(1))?.closest("details.sequence");
    if (card) card.open = true;
  }
  revealCard(location.hash);
  window.addEventListener("hashchange", () => revealCard(location.hash));
  document.addEventListener("click", event => {
    const link = event.target.closest('a[href^="#"]');
    if (link) revealCard(link.hash);
  });
  for (const card of cards) {
    card.addEventListener("toggle", () => {
      if (!card.open && active && card.contains(active)) close();
    });
  }
  let closedBeforePrint = [];
  window.addEventListener("beforeprint", () => {
    close();
    closedBeforePrint = Array.from(cards).filter(card => !card.open);
    for (const card of closedBeforePrint) card.open = true;
  });
  window.addEventListener("afterprint", () => {
    for (const card of closedBeforePrint) card.open = false;
  });

  function close() {
    clearTimeout(closeTimer);
    if (!active) return;
    active.setAttribute("aria-expanded", "false");
    note.classList.remove("open");
    active = note = null;
  }

  function open(arrow, point) {
    close();
    active = arrow;
    note = document.getElementById(arrow.getAttribute("aria-controls"));
    arrow.setAttribute("aria-expanded", "true");
    note.classList.add("open");

    const bounds = arrow.getBoundingClientRect();
    const x = point ? point.clientX : bounds.left + bounds.width / 2;
    const y = point ? point.clientY : bounds.bottom;
    const left = Math.max(8, Math.min(x - note.offsetWidth / 2, document.documentElement.clientWidth - note.offsetWidth - 8));
    const top = y + note.offsetHeight + 12 <= window.innerHeight
      ? y + 6
      : Math.max(8, (point ? y : bounds.top) - note.offsetHeight - 6);
    note.style.left = left + "px";
    note.style.top = top + "px";
  }

  function leave() {
    clearTimeout(closeTimer);
    closeTimer = setTimeout(close, 180);
  }

  for (const arrow of document.querySelectorAll(".sequence .message")) {
    arrow.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse") open(arrow, event);
    });
    arrow.addEventListener("pointerleave", event => {
      if (active === arrow && event.pointerType === "mouse") leave();
    });
    arrow.addEventListener("focus", () => open(arrow));
    arrow.addEventListener("blur", event => {
      if (active === arrow && !note.contains(event.relatedTarget)) close();
    });
    arrow.addEventListener("click", event => open(arrow, event));
    arrow.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        open(arrow);
      }
      if (active === arrow && event.key === "Tab" && !event.shiftKey) {
        const link = note.querySelector("a");
        if (link) {
          event.preventDefault();
          link.focus();
        }
      }
    });
  }

  for (const panel of document.querySelectorAll(".message-note")) {
    panel.addEventListener("pointerenter", () => clearTimeout(closeTimer));
    panel.addEventListener("pointerleave", leave);
    panel.addEventListener("focusout", close);
    panel.addEventListener("click", event => {
      if (event.target.closest("a")) close();
    });
    panel.addEventListener("keydown", event => {
      if (event.key !== "Tab" || !active) return;
      const next = event.shiftKey ? active : active.nextElementSibling;
      if (next?.matches(".message")) {
        event.preventDefault();
        next.focus();
      }
    });
  }

  document.addEventListener("pointerdown", event => {
    if (active && !active.contains(event.target) && !note.contains(event.target)) close();
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && active) {
      if (note.contains(document.activeElement)) active.focus();
      close();
    }
  });
  window.addEventListener("resize", close);
  document.addEventListener("scroll", event => {
    if (note?.contains(event.target)) return;
    if (active && document.activeElement === active) open(active);
    else close();
  }, true);
})();
