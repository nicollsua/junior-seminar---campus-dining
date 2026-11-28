/* "Available Now" page: today's menu for the current meal, grouped by station. */
(function () {
  const groupsEl = document.getElementById("menu-groups");
  const metaEl = document.getElementById("menu-meta");
  const headingEl = document.getElementById("menu-heading");
  const dateInput = document.getElementById("menu-date");
  const tabs = document.querySelectorAll(".period-tabs [data-period]");

  let period = groupsEl.dataset.defaultPeriod;
  let foods = new Map();

  const filters = new FilterBar(load);
  wireFoodCards(groupsEl, (id) => foods.get(id));

  tabs.forEach((tab) => tab.addEventListener("click", () => {
    period = tab.dataset.period;
    tabs.forEach((t) => t.setAttribute("aria-selected", String(t === tab)));
    load();
  }));
  dateInput.addEventListener("change", load);

  function timeAgo(iso) {
    const d = new Date(iso);
    return d.toLocaleString([], { weekday: "short", hour: "numeric", minute: "2-digit" });
  }

  async function load() {
    const params = filters.params();
    params.delete("sort");
    params.set("period", period);
    params.set("date", dateInput.value);

    let data;
    try {
      data = await getJSON(`/api/menu?${params}`);
    } catch (e) {
      groupsEl.innerHTML = `<div class="empty"><span class="big">😕</span>Couldn't load the menu. Check your connection and try again.</div>`;
      return;
    }

    foods = new Map(data.items.map((f) => [f.id, f]));
    const label = period[0].toUpperCase() + period.slice(1);
    headingEl.textContent = data.is_today ? `${label} Menu` : `${label} Menu · ${data.date}`;

    let meta = `${data.available_count} of ${data.count} items available`;
    if (data.last_update) meta += ` · Last updated by ${data.last_update.by} (${timeAgo(data.last_update.at)})`;
    else meta += " · Showing the planned weekly menu (not updated by staff yet)";
    metaEl.textContent = meta;

    if (!data.items.length) {
      groupsEl.innerHTML = `<div class="empty"><span class="big">🍽️</span>
        ${filters.isActive() ? "Nothing matches those filters for this meal. Try removing one." : "No menu posted for this meal yet."}
      </div>`;
      return;
    }

    // group cards by station
    const groups = {};
    data.items.forEach((f) => { (groups[f.station] = groups[f.station] || []).push(f); });

    groupsEl.innerHTML = Object.entries(groups).map(([station, items]) => `
      <div class="section">
        <h3>${escapeHtml(station)} <span class="muted small">(${items.length})</span></h3>
        <div class="food-grid">${items.map(foodCard).join("")}</div>
      </div>`).join("");
  }

  load();

  // refresh every minute so "ran out" updates from workers show up without reloading
  setInterval(() => {
    if (!document.hidden && dateInput.value === groupsEl.dataset.today) load();
  }, 60000);
})();
