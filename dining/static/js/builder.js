/* Meal builder: pick foods, see totals. The math happens on the server (/api/meal)
   so the numbers always match the database. */
(function () {
  const trayList = document.getElementById("tray-list");
  const quickAdd = document.getElementById("quick-add");
  const quickSearch = document.getElementById("quick-search");
  const onlyNow = document.getElementById("only-now");
  const goalSelect = document.getElementById("goal");
  const dvBars = document.getElementById("dv-bars");
  const savedList = document.getElementById("saved-list");
  const SAVED_KEY = "fiskDiningSavedMeals";
  const GOAL_KEY = "fiskDiningGoal";

  let allFoods = [];
  let menuNowIds = new Set();
  let donut = null;

  const DV_ROWS = [
    ["calories", "Calories", ""],
    ["protein_g", "Protein", "g"],
    ["carbs_g", "Carbs", "g"],
    ["fat_g", "Fat", "g"],
    ["sugar_g", "Sugar", "g"],
    ["fiber_g", "Fiber", "g"],
    ["sodium_mg", "Sodium", "mg"],
  ];

  try { goalSelect.value = localStorage.getItem(GOAL_KEY) || "standard"; } catch (e) { /* ignore */ }
  if (!goalSelect.value) goalSelect.value = "standard";

  /* ---------- quick add list ---------- */
  function renderQuickAdd() {
    const q = quickSearch.value.trim().toLowerCase();
    let list = allFoods;
    if (onlyNow.checked && menuNowIds.size) list = list.filter((f) => menuNowIds.has(f.id));
    if (q) list = list.filter((f) => f.name.toLowerCase().includes(q) || f.station.toLowerCase().includes(q));

    quickAdd.innerHTML = list.length ? list.map((f) => `
      <div class="quick-add-item">
        <div>
          <span>${f.emoji} ${escapeHtml(f.name)}</span>
          <div class="small muted">${f.calories} cal · ${f.protein_g}g protein · ${money(f.price)}</div>
        </div>
        <button type="button" class="btn btn-primary btn-sm" data-add="${f.id}" aria-label="Add ${escapeHtml(f.name)}">+ Add</button>
      </div>`).join("") : `<p class="muted small">No foods found.</p>`;
  }

  quickAdd.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-add]");
    if (!btn) return;
    const food = allFoods.find((f) => f.id === Number(btn.dataset.add));
    Tray.add(food.id, food.name);
  });
  quickSearch.addEventListener("input", renderQuickAdd);
  onlyNow.addEventListener("change", renderQuickAdd);

  /* ---------- tray + totals ---------- */
  async function refresh() {
    const items = Tray.get();
    let data;
    try {
      data = await getJSON("/api/meal", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ items, goal: goalSelect.value }),
      });
    } catch (e) {
      toast("Couldn't calculate totals, try again.");
      return;
    }
    renderTray(data);
    renderTotals(data);
  }

  function renderTray(data) {
    if (!data.items.length) {
      trayList.innerHTML = `<li class="empty"><span class="big">🍽️</span>Your plate is empty. Add something below or from the menu!</li>`;
      return;
    }
    trayList.innerHTML = data.items.map((item, i) => `
      ${i > 0 ? '<li class="plus-sign" aria-hidden="true">+</li>' : ""}
      <li class="tray-item">
        <div class="emoji" aria-hidden="true">${item.emoji}</div>
        <div>
          <h4>${escapeHtml(item.name)}</h4>
          <p>${item.calories} cal · ${item.protein_g}g P · ${item.carbs_g}g C · ${item.fat_g}g F · ${money(item.price)} each</p>
        </div>
        <div class="qty">
          <button type="button" data-qty="${item.id}" data-delta="-1" aria-label="One less ${escapeHtml(item.name)}">−</button>
          <span>${item.qty}</span>
          <button type="button" data-qty="${item.id}" data-delta="1" aria-label="One more ${escapeHtml(item.name)}">+</button>
        </div>
      </li>`).join("");
  }

  trayList.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-qty]");
    if (!btn) return;
    const id = Number(btn.dataset.qty);
    const current = Tray.get().find((i) => i.id === id);
    if (current) Tray.setQty(id, current.qty + Number(btn.dataset.delta));
  });

  function renderTotals(data) {
    const t = data.totals;
    document.querySelector('[data-total="calories"]').textContent = Math.round(t.calories);
    document.querySelector('[data-total="cost"]').textContent = money(data.cost);
    document.querySelector('[data-total="protein_g"]').textContent = t.protein_g;
    document.querySelector('[data-total="carbs_g"]').textContent = t.carbs_g;
    document.querySelector('[data-total="fat_g"]').textContent = t.fat_g;
    document.querySelector('[data-total="protein_per_dollar"]').textContent = data.protein_per_dollar;

    // donut
    const empty = !data.items.length || t.calories === 0;
    document.getElementById("donut-empty").classList.toggle("hidden", !empty);
    if (donut) { donut.destroy(); donut = null; }
    if (!empty && window.Chart) donut = macroDonut(document.getElementById("meal-donut"), t.protein_g, t.carbs_g, t.fat_g);
    document.getElementById("meal-legend").innerHTML = empty ? "" : macroLegend(t.protein_g, t.carbs_g, t.fat_g);

    // daily value bars
    const goal = data.goal_values;
    document.getElementById("goal-note").textContent =
      `Based on the "${goal.label}" goal. Sodium and sugar turn red if you go over.`;
    dvBars.innerHTML = DV_ROWS.map(([key, label, unit]) => {
      const pct = data.percent_dv[key];
      const limitType = key === "sodium_mg" || key === "sugar_g";
      const over = pct > 100 && (limitType || key === "calories");
      return `
        <div class="dv-bar ${over ? "over" : ""}">
          <div class="top"><span>${label}</span><span>${Math.round(t[key])}${unit} / ${goal[key]}${unit} · ${pct}%</span></div>
          <div class="track" role="progressbar" aria-label="${label}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.min(pct, 100)}">
            <div class="fill" style="width:${Math.min(pct, 100)}%"></div>
          </div>
        </div>`;
    }).join("");
  }

  goalSelect.addEventListener("change", () => {
    try { localStorage.setItem(GOAL_KEY, goalSelect.value); } catch (e) { /* ignore */ }
    refresh();
  });
  document.getElementById("clear-tray").addEventListener("click", () => {
    if (Tray.count() && confirm("Clear your whole meal?")) Tray.clear();
  });
  document.addEventListener("tray:change", refresh);

  /* ---------- saved meals (this device only) ---------- */
  function getSaved() {
    try { return JSON.parse(localStorage.getItem(SAVED_KEY) || "[]"); } catch (e) { return []; }
  }
  function setSaved(list) {
    try { localStorage.setItem(SAVED_KEY, JSON.stringify(list)); } catch (e) { toast("Couldn't save on this browser."); }
    renderSaved();
  }
  function renderSaved() {
    const saved = getSaved();
    savedList.innerHTML = saved.length ? saved.map((m, i) => `
      <div class="quick-add-item" style="margin-bottom:8px">
        <div><span>${escapeHtml(m.name)}</span>
          <div class="small muted">${m.items.reduce((s, x) => s + x.qty, 0)} items</div></div>
        <div style="display:flex;gap:6px">
          <button type="button" class="btn btn-primary btn-sm" data-load="${i}">Load</button>
          <button type="button" class="btn btn-danger btn-sm" data-delete="${i}" aria-label="Delete ${escapeHtml(m.name)}">✕</button>
        </div>
      </div>`).join("") : `<p class="muted small">No saved meals yet. Build a plate you like and hit "Save meal".</p>`;
  }
  savedList.addEventListener("click", (e) => {
    const saved = getSaved();
    const load = e.target.closest("[data-load]");
    const del = e.target.closest("[data-delete]");
    if (load) { Tray.save(saved[Number(load.dataset.load)].items); toast("Meal loaded"); }
    if (del) { saved.splice(Number(del.dataset.delete), 1); setSaved(saved); }
  });
  document.getElementById("save-meal").addEventListener("click", () => {
    const items = Tray.get();
    if (!items.length) return toast("Add some food first!");
    const name = (prompt("Name this meal (ex: Post-gym lunch)") || "").trim().slice(0, 40);
    if (!name) return;
    const saved = getSaved();
    saved.unshift({ name, items });
    setSaved(saved.slice(0, 10));
    toast("Saved!");
  });

  /* ---------- share a meal with a link like /builder?meal=14:1,33:2 ---------- */
  function loadFromUrl() {
    const raw = new URLSearchParams(location.search).get("meal");
    if (!raw) return;
    const items = raw.split(",").map((part) => {
      const [id, qty] = part.split(":").map(Number);
      return { id, qty: qty || 1 };
    }).filter((i) => Number.isInteger(i.id) && i.id > 0 && i.qty > 0).slice(0, 20);
    if (items.length) {
      Tray.save(items);
      toast("Loaded a shared meal 🍽️");
    }
    history.replaceState(null, "", location.pathname);
  }

  document.getElementById("share-meal").addEventListener("click", async () => {
    const items = Tray.get();
    if (!items.length) return toast("Add some food first!");
    const url = `${location.origin}/builder?meal=${items.map((i) => `${i.id}:${i.qty}`).join(",")}`;
    try {
      await navigator.clipboard.writeText(url);
      toast("Link copied! Send it to your friends");
    } catch (e) {
      prompt("Copy this link:", url);
    }
  });

  /* ---------- start ---------- */
  async function init() {
    loadFromUrl();
    try {
      const [foods, menu] = await Promise.all([getJSON("/api/foods"), getJSON("/api/menu")]);
      allFoods = foods.items;
      menuNowIds = new Set(menu.items.filter((f) => f.available).map((f) => f.id));
    } catch (e) {
      quickAdd.innerHTML = `<p class="muted small">Couldn't load foods.</p>`;
    }
    renderQuickAdd();
    renderSaved();
    refresh();
  }
  init();
})();
