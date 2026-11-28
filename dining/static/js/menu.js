/* Full Menu page: every food with filters + sorting. */
(function () {
  const grid = document.getElementById("food-grid");
  const countEl = document.getElementById("result-count");
  let foods = new Map();

  const filters = new FilterBar(load);
  wireFoodCards(grid, (id) => foods.get(id));

  async function load() {
    let data;
    try {
      data = await getJSON(`/api/foods?${filters.params()}`);
    } catch (e) {
      grid.innerHTML = `<div class="empty"><span class="big">😕</span>Couldn't load the menu.</div>`;
      return;
    }
    foods = new Map(data.items.map((f) => [f.id, f]));
    countEl.textContent = `${data.count} item${data.count === 1 ? "" : "s"}`;
    grid.innerHTML = data.items.length
      ? data.items.map(foodCard).join("")
      : `<div class="empty" style="grid-column:1/-1"><span class="big">🔍</span>No foods match those filters.</div>`;
  }

  load();
})();
