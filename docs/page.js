// Homepage behaviour: section highlighting and progress in the sticky menu,
// tabs for the projected outcomes, and the vacancy tax preview card.
(function () {
  // ---- Sticky menu: highlight the section in view, show reading progress ----
  const links = Array.from(document.querySelectorAll('.toc a[href^="#"]'));
  const sections = links.map(a => document.querySelector(a.getAttribute("href"))).filter(Boolean);
  const bar = document.querySelector(".progress span");
  const tocBar = document.querySelector(".toc-bar");

  function onScroll() {
    const offset = (tocBar ? tocBar.offsetHeight : 0) + 40;
    let current = null;
    sections.forEach(sec => { if (sec.getBoundingClientRect().top <= offset) current = sec; });
    links.forEach(a => {
      const on = current && a.getAttribute("href") === "#" + current.id;
      a.classList.toggle("active", !!on);
      if (on) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
    // Keep the active link visible when the menu scrolls sideways on phones
    const active = links.find(a => a.classList.contains("active"));
    const nav = document.querySelector(".toc");
    if (active && nav && nav.scrollWidth > nav.clientWidth) {
      const l = active.offsetLeft, r = l + active.offsetWidth;
      if (l < nav.scrollLeft || r > nav.scrollLeft + nav.clientWidth) nav.scrollLeft = l - 16;
    }
    if (bar) {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.width = (max > 0 ? Math.min(100, (window.scrollY / max) * 100) : 0) + "%";
    }
  }
  let ticking = false;
  window.addEventListener("scroll", () => {
    if (!ticking) { ticking = true; requestAnimationFrame(() => { onScroll(); ticking = false; }); }
  }, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  // ---- Projected outcomes as tabs ----
  document.querySelectorAll(".outcome-tabs").forEach(box => {
    const panels = Array.from(box.querySelectorAll(":scope > .outcome"));
    const list = document.createElement("div");
    list.className = "tablist";
    list.setAttribute("role", "tablist");
    list.setAttribute("aria-label", "Projected outcomes by option");
    const tabs = panels.map((panel, i) => {
      const tab = document.createElement("button");
      tab.type = "button";
      tab.id = panel.id + "-tab";
      tab.textContent = panel.dataset.tab;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      tab.addEventListener("click", () => select(i));
      tab.addEventListener("keydown", e => {
        const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        if (!step) return;
        e.preventDefault();
        const j = (i + step + tabs.length) % tabs.length;
        select(j);
        tabs[j].focus();
      });
      list.appendChild(tab);
      return tab;
    });
    function select(i) {
      tabs.forEach((t, j) => {
        t.setAttribute("aria-selected", i === j ? "true" : "false");
        t.tabIndex = i === j ? 0 : -1;
        panels[j].hidden = i !== j;
      });
    }
    box.classList.add("tabbed");
    box.insertBefore(list, panels[0]);
    select(0);
    // Print every option, not just the open tab
    window.addEventListener("beforeprint", () => panels.forEach(p => { p.hidden = false; }));
    window.addEventListener("afterprint", () => select(tabs.findIndex(t => t.getAttribute("aria-selected") === "true")));
  });

  // ---- Vacancy tax preview card ----
  // Assessed value of the 498 taxable vacant homes, the same base the calculator
  // uses for "Vacant homes only" (data/property_layers.js, 2026 tax roll).
  const VACANT_HOME_VALUE = 169841100;
  const rate = document.getElementById("miniRate");
  if (rate) {
    const out = document.getElementById("miniRateOut");
    const rev = document.getElementById("miniRev");
    const link = document.getElementById("miniLink");
    const update = () => {
      const r = parseFloat(rate.value);
      const dollars = VACANT_HOME_VALUE * r / 100;
      out.textContent = r + "%";
      rev.textContent = "$" + (dollars / 1e6).toFixed(1) + "M";
      link.href = "calculator.html?rate=" + r;
    };
    rate.addEventListener("input", update);
    update();
  }
})();
