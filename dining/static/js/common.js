/* Shared code for every page: the meal tray, food cards, the "More Info" popup, and filters. */

// Macro colors (blue / orange / aqua). These three are colorblind-safe together.
const MACRO_COLORS = { protein: "#257de0", carbs: "#f47230", fat: "#00b894" };
const DIET_LABELS = { vegan: "Vegan", vegetarian: "Vegetarian", gluten_free: "Gluten-Free", halal: "Halal" };

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
  ));
}

function money(n) {
  return "$" + Number(n || 0).toFixed(2);
}

async function getJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(`Request failed (${res.status})`);
  return res.json();
}

function toast(message) {
  document.querySelectorAll(".toast").forEach((t) => t.remove());
  const el = document.createElement("div");
  el.className = "toast";
  el.setAttribute("role", "status");
  el.textContent = message;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 2200);
}

/* ---------------- Meal tray (saved in the browser so it survives page changes) ---------------- */
const Tray = {
  KEY: "fiskDiningTray",

  get() {
    try {
      const data = JSON.parse(localStorage.getItem(this.KEY) || "[]");
      return Array.isArray(data) ? data : [];
    } catch (e) {
      return this._memory || [];  // private browsing / storage blocked
    }
  },

  save(items) {
    this._memory = items;
    try { localStorage.setItem(this.KEY, JSON.stringify(items)); } catch (e) { /* ignore */ }
    this.updateBadges();
    document.dispatchEvent(new CustomEvent("tray:change"));
  },

  add(id, name) {
    const items = this.get();
    const found = items.find((i) => i.id === id);
    if (found) found.qty = Math.min(found.qty + 1, 20);
    else items.push({ id, qty: 1 });
    this.save(items);
    toast(`Added ${name || "item"} to your meal 🍽️`);
  },

  setQty(id, qty) {
    let items = this.get();
    if (qty <= 0) items = items.filter((i) => i.id !== id);
    else items.forEach((i) => { if (i.id === id) i.qty = Math.min(qty, 20); });
    this.save(items);
  },

  clear() { this.save([]); },

  count() { return this.get().reduce((sum, i) => sum + i.qty, 0); },

  updateBadges() {
    const n = this.count();
    document.querySelectorAll("[data-tray-count]").forEach((el) => {
      el.textContent = n;
      el.hidden = n === 0;
    });
  },
};

/* ---------------- Food cards ---------------- */
function tagsHtml(food) {
  return food.diets.map((d) => `<span class="tag tag-${d}">${DIET_LABELS[d]}</span>`).join("");
}

function foodCard(food) {
  const soldOut = food.available === false;
  return `
    <article class="food-card ${soldOut ? "sold-out" : ""}" data-id="${food.id}">
      <div class="food-thumb">
        <span class="station-tag">${escapeHtml(food.station)}</span>
        <span class="price-tag">${money(food.price)}</span>
        <span aria-hidden="true">${food.emoji}</span>
      </div>
      <div class="food-body">
        <h3>${escapeHtml(food.name)}</h3>
        <div class="macro-row">
          <span><b>${food.calories}</b> cal</span>
          <span><b>${food.protein_g}g</b> protein</span>
          <span><b>${food.carbs_g}g</b> carbs</span>
          <span><b>${food.fat_g}g</b> fat</span>
        </div>
        <div class="tags">
          ${soldOut ? '<span class="tag tag-soldout">Ran out</span>' : ""}
          ${tagsHtml(food)}
        </div>
        <div class="food-actions">
          <button type="button" class="btn btn-info" data-action="info">More Info</button>
          <button type="button" class="btn btn-ghost btn-sm" data-action="add" ${soldOut ? "disabled" : ""}
            aria-label="Add ${escapeHtml(food.name)} to meal">+ Add</button>
        </div>
      </div>
    </article>`;
}

// one click handler for all cards on the page (event delegation)
function wireFoodCards(container, getFood) {
  container.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-action]");
    if (!btn) return;
    const card = btn.closest(".food-card");
    const food = getFood(Number(card.dataset.id));
    if (!food) return;
    if (btn.dataset.action === "add") Tray.add(food.id, food.name);
    if (btn.dataset.action === "info") openFoodModal(food.id);
  });
}

/* ---------------- Charts ---------------- */
function macroDonut(canvas, protein, carbs, fat) {
  // calories from each macro: protein + carbs = 4 cal/g, fat = 9 cal/g
  const cals = [protein * 4, carbs * 4, fat * 9];
  const total = cals.reduce((a, b) => a + b, 0) || 1;
  return new Chart(canvas, {
    type: "doughnut",
    data: {
      labels: ["Protein", "Carbs", "Fat"],
      datasets: [{
        data: cals,
        backgroundColor: [MACRO_COLORS.protein, MACRO_COLORS.carbs, MACRO_COLORS.fat],
        borderColor: "#ffffff",
        borderWidth: 2,
        hoverOffset: 6,
      }],
    },
    options: {
      cutout: "62%",
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => {
              const grams = [protein, carbs, fat][ctx.dataIndex];
              const pct = Math.round((100 * ctx.parsed) / total);
              return ` ${ctx.label}: ${grams}g · ${Math.round(ctx.parsed)} cal (${pct}%)`;
            },
          },
        },
      },
    },
  });
}

function macroLegend(protein, carbs, fat) {
  const cals = { protein: protein * 4, carbs: carbs * 4, fat: fat * 9 };
  const total = cals.protein + cals.carbs + cals.fat || 1;
  const row = (key, label, grams) =>
    `<span><i style="background:${MACRO_COLORS[key]}"></i>${label} ${grams}g (${Math.round((100 * cals[key]) / total)}%)</span>`;
  return `<div class="chart-legend">${row("protein", "Protein", protein)}${row("carbs", "Carbs", carbs)}${row("fat", "Fat", fat)}</div>`;
}

/* ---------------- "More Info" popup ---------------- */
let modalChart = null;

function nutritionLabel(f) {
  const dv = (val, max) => Math.round((100 * val) / max) + "%";
  return `
    <div class="nf-label" aria-label="Nutrition facts">
      <h3>Nutrition Facts</h3>
      <div class="nf-serving">Serving size <b>${escapeHtml(f.serving_size)}</b></div>
      <div class="nf-row nf-cal"><span>Calories</span><span>${f.calories}</span></div>
      <div class="nf-row thick"><span></span><b>% Daily Value*</b></div>
      <div class="nf-row"><span><b>Total Fat</b> ${f.fat_g}g</span><b>${dv(f.fat_g, 78)}</b></div>
      <div class="nf-row"><span><b>Sodium</b> ${f.sodium_mg}mg</span><b>${dv(f.sodium_mg, 2300)}</b></div>
      <div class="nf-row"><span><b>Total Carbohydrate</b> ${f.carbs_g}g</span><b>${dv(f.carbs_g, 275)}</b></div>
      <div class="nf-row indent"><span>Dietary Fiber ${f.fiber_g}g</span><b>${dv(f.fiber_g, 28)}</b></div>
      <div class="nf-row indent"><span>Total Sugars ${f.sugar_g}g</span><span></span></div>
      <div class="nf-row thick"><span><b>Protein</b> ${f.protein_g}g</span><b>${dv(f.protein_g, 50)}</b></div>
      <div class="nf-note">* % Daily Value is based on a 2,000 calorie diet. Values are estimates.</div>
    </div>`;
}

async function openFoodModal(id) {
  let f;
  try {
    f = await getJSON(`/api/foods/${id}`);
  } catch (e) {
    toast("Couldn't load that item, try again.");
    return;
  }

  closeModal();
  const backdrop = document.createElement("div");
  backdrop.className = "modal-backdrop";
  backdrop.innerHTML = `
    <div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <div class="modal-head">
        <div>
          <h2 id="modal-title">${f.emoji} ${escapeHtml(f.name)}</h2>
          <p>${escapeHtml(f.station)} · ${escapeHtml(f.serving_size)} · ${money(f.price)}</p>
        </div>
        <button class="modal-close" type="button" aria-label="Close">✕</button>
      </div>
      <div class="modal-body">
        <div>
          <p style="margin-top:0">${escapeHtml(f.description)}</p>
          ${nutritionLabel(f)}
        </div>
        <div>
          <h3>Where the calories come from</h3>
          <div class="chart-box" style="height:220px"><canvas id="modal-donut" aria-label="Macro breakdown chart" role="img"></canvas></div>
          ${macroLegend(f.protein_g, f.carbs_g, f.fat_g)}
          <h3 style="margin-top:16px">Dietary info</h3>
          <div class="tags">${tagsHtml(f) || '<span class="muted small">No dietary tags</span>'}</div>
          <h3 style="margin-top:14px">Contains</h3>
          <p class="small" style="margin:0">${f.allergens.length ? f.allergens.map(escapeHtml).join(", ") : "No major allergens listed"}</p>
          <p class="small muted" style="margin-top:12px">${(f.protein_g / f.price).toFixed(1)}g of protein per dollar</p>
        </div>
      </div>
      <div class="modal-foot">
        <button type="button" class="btn btn-ghost" data-close>Close</button>
        <button type="button" class="btn btn-gold" data-add>+ Add to my meal</button>
      </div>
    </div>`;
  document.body.appendChild(backdrop);
  document.body.style.overflow = "hidden";

  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop || e.target.closest(".modal-close") || e.target.closest("[data-close]")) closeModal();
    if (e.target.closest("[data-add]")) { Tray.add(f.id, f.name); closeModal(); }
  });
  backdrop.querySelector(".modal-close").focus();

  if (window.Chart) {
    modalChart = macroDonut(backdrop.querySelector("#modal-donut"), f.protein_g, f.carbs_g, f.fat_g);
  }
}

function closeModal() {
  if (modalChart) { modalChart.destroy(); modalChart = null; }
  document.querySelectorAll(".modal-backdrop").forEach((m) => m.remove());
  document.body.style.overflow = "";
}

document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeModal(); });

/* ---------------- Filter bar ---------------- */
class FilterBar {
  constructor(onChange) {
    this.onChange = onChange;
    this.root = document.getElementById("filters");
    this.search = document.getElementById("search");
    this.sort = document.getElementById("sort");
    this.station = "";
    if (!this.root) return;

    let timer;
    this.search.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => this.onChange(), 250);  // wait until they stop typing
    });
    if (this.sort) this.sort.addEventListener("change", () => this.onChange());

    this.root.addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      if (chip.id === "clear-filters") return this.clear();
      if (chip.hasAttribute("data-station")) {
        this.station = chip.dataset.station;
        this.root.querySelectorAll("[data-station]").forEach((c) =>
          c.setAttribute("aria-pressed", String(c === chip)));
      } else {
        chip.setAttribute("aria-pressed", chip.getAttribute("aria-pressed") === "true" ? "false" : "true");
      }
      this.onChange();
    });
  }

  clear() {
    this.root.querySelectorAll("[data-diet],[data-exclude]").forEach((c) => c.setAttribute("aria-pressed", "false"));
    this.root.querySelectorAll("[data-station]").forEach((c) =>
      c.setAttribute("aria-pressed", String(c.dataset.station === "")));
    this.station = "";
    this.search.value = "";
    if (this.sort) this.sort.value = "name";
    this.onChange();
  }

  params() {
    const p = new URLSearchParams();
    if (!this.root) return p;
    this.root.querySelectorAll('[data-diet][aria-pressed="true"]').forEach((c) => p.append("diet", c.dataset.diet));
    this.root.querySelectorAll('[data-exclude][aria-pressed="true"]').forEach((c) => p.append("exclude", c.dataset.exclude));
    if (this.search.value.trim()) p.set("q", this.search.value.trim());
    if (this.sort) p.set("sort", this.sort.value);
    if (this.station) p.set("station", this.station);
    return p;
  }

  isActive() {
    const p = this.params();
    p.delete("sort");
    return [...p.keys()].length > 0;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  Tray.updateBadges();
  // deep link to a food's info popup, ex: /menu#food-10
  const match = location.hash.match(/^#food-(\d+)$/);
  if (match) openFoodModal(Number(match[1]));
});
