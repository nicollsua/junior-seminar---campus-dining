/* Insights page charts (Chart.js). One color for single-series charts, macro colors for the stacked one. */
(function () {
  const SERIES = "#257de0";
  const GRID = "#e8ecf2";
  const TEXT = "#5c6878";

  Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
  Chart.defaults.color = TEXT;
  Chart.defaults.plugins.tooltip.backgroundColor = "#13365f";
  Chart.defaults.plugins.tooltip.padding = 10;
  Chart.defaults.plugins.tooltip.cornerRadius = 8;
  Chart.defaults.maintainAspectRatio = false;

  const axis = (extra = {}) => ({
    grid: { color: GRID, drawTicks: false },
    border: { display: false },
    ticks: { padding: 6 },
    ...extra,
  });

  function barChart(id, labels, values, { horizontal = false, format = (v) => v, tick = format, label = "" } = {}) {
    return new Chart(document.getElementById(id), {
      type: "bar",
      data: {
        labels,
        datasets: [{
          label,
          data: values,
          backgroundColor: SERIES,
          hoverBackgroundColor: "#13365f",
          borderRadius: 4,
          borderSkipped: "start",   // rounded on the data end only
          maxBarThickness: 28,
        }],
      },
      options: {
        indexAxis: horizontal ? "y" : "x",
        plugins: {
          legend: { display: false },  // single series: the title names it
          tooltip: { callbacks: { label: (ctx) => ` ${format(horizontal ? ctx.parsed.x : ctx.parsed.y)}` } },
        },
        scales: horizontal
          ? { x: axis({ beginAtZero: true, ticks: { callback: tick } }), y: axis({ grid: { display: false } }) }
          : { y: axis({ beginAtZero: true, ticks: { callback: tick } }), x: axis({ grid: { display: false } }) },
      },
    });
  }

  function table(key, headers, rows) {
    const el = document.querySelector(`[data-table="${key}"]`);
    el.innerHTML = `<div class="table-wrap"><table>
      <thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead>
      <tbody>${rows.map((r) => `<tr>${r.map((c) => `<td>${escapeHtml(c)}</td>`).join("")}</tr>`).join("")}</tbody>
    </table></div>`;
  }

  async function init() {
    let s;
    try {
      s = await getJSON("/api/stats");
    } catch (e) {
      document.querySelector(".chart-grid").innerHTML =
        `<div class="empty"><span class="big">😕</span>Couldn't load insights.</div>`;
      return;
    }

    // KPI tiles
    const k = s.kpis;
    document.querySelector('[data-kpi="total_items"]').textContent = k.total_items;
    document.querySelector('[data-kpi="available_now"]').innerHTML = `${k.available_now}<small> / ${k.on_menu_now}</small>`;
    document.querySelector('[data-kpi-label="available"]').textContent = `On the ${k.period.toLowerCase()} menu`;
    document.querySelector('[data-kpi="vegan_now"]').textContent = k.vegan_now;
    document.querySelector('[data-kpi="meal_price"]').innerHTML = `$${k.meal_price.toFixed(0)}<small> flat</small>`;
    document.querySelector('[data-kpi="avg_entree_calories"]').textContent = k.avg_entree_calories;

    // 1. leanest protein (protein per 100 calories)
    barChart("chart-lean", s.top_lean_protein.map((d) => d.name), s.top_lean_protein.map((d) => d.value),
      { horizontal: true, format: (v) => `${v}g per 100 cal`, tick: (v) => `${v}g` });
    table("lean", ["Food", "Protein", "Calories", "g per 100 cal"],
      s.top_lean_protein.map((d) => [d.name, `${d.protein_g}g`, d.calories, d.value]));

    // 2. macro split by station (100% stacked, 3 series -> legend on)
    new Chart(document.getElementById("chart-macros"), {
      type: "bar",
      data: {
        labels: s.macro_by_station.map((d) => d.station),
        datasets: [
          ["protein", "Protein"], ["carbs", "Carbs"], ["fat", "Fat"],
        ].map(([key, label]) => ({
          label,
          data: s.macro_by_station.map((d) => d[key]),
          backgroundColor: MACRO_COLORS[key],
          borderColor: "#ffffff",
          borderWidth: { left: 1, right: 1 },  // small white gap between segments
          maxBarThickness: 26,
        })),
      },
      options: {
        indexAxis: "y",
        plugins: {
          legend: { position: "top", align: "start", labels: { boxWidth: 12, boxHeight: 12, useBorderRadius: true, borderRadius: 3 } },
          tooltip: { mode: "index", callbacks: { label: (ctx) => ` ${ctx.dataset.label}: ${ctx.parsed.x}% of calories` } },
        },
        scales: {
          x: axis({ stacked: true, max: 100, ticks: { callback: (v) => `${v}%` } }),
          y: axis({ stacked: true, grid: { display: false } }),
        },
      },
    });
    table("macros", ["Station", "Protein", "Carbs", "Fat"],
      s.macro_by_station.map((d) => [d.station, `${d.protein}%`, `${d.carbs}%`, `${d.fat}%`]));

    // 3. calories by station
    barChart("chart-cal", s.avg_calories_by_station.map((d) => d.label), s.avg_calories_by_station.map((d) => d.value),
      { format: (v) => `${v} cal`, tick: (v) => v });
    table("cal", ["Station", "Avg calories"], s.avg_calories_by_station.map((d) => [d.label, d.value]));

    // 4. sugar by category
    barChart("chart-sugar", s.avg_sugar_by_category.map((d) => d.label), s.avg_sugar_by_category.map((d) => d.value),
      { format: (v) => `${v}g sugar`, tick: (v) => `${v}g` });
    table("sugar", ["Category", "Avg sugar"], s.avg_sugar_by_category.map((d) => [d.label, `${d.value}g`]));

    // 5. diet counts (bar, not pie, because the groups overlap)
    barChart("chart-diets", s.diet_counts.map((d) => d.label), s.diet_counts.map((d) => d.value),
      { horizontal: true, format: (v) => `${v} foods`, tick: (v) => v });
    table("diets", ["Diet", "Foods"], s.diet_counts.map((d) => [d.label, d.value]));

    // 6. calories vs protein scatter
    new Chart(document.getElementById("chart-scatter"), {
      type: "scatter",
      data: {
        datasets: [{
          label: "Foods",
          data: s.calories_vs_protein,
          backgroundColor: SERIES + "cc",
          borderColor: "#ffffff",
          borderWidth: 2,
          pointRadius: 6,
          pointHoverRadius: 9,
          pointHitRadius: 10,
        }],
      },
      options: {
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: (items) => items[0].raw.name,
              label: (ctx) => ` ${ctx.raw.x} cal · ${ctx.raw.y}g protein`,
            },
          },
        },
        scales: {
          x: axis({ beginAtZero: true, title: { display: true, text: "Calories" } }),
          y: axis({ beginAtZero: true, title: { display: true, text: "Protein (g)" } }),
        },
      },
    });
    table("scatter", ["Food", "Calories", "Protein"],
      s.calories_vs_protein.map((d) => [d.name, d.x, `${d.y}g`]));

    // ran out list
    const ranOut = document.getElementById("ran-out");
    ranOut.innerHTML = s.most_ran_out.length
      ? `<ol>${s.most_ran_out.map((r) => `<li><b>${escapeHtml(r.name)}</b> ran out ${r.times} time${r.times === 1 ? "" : "s"}</li>`).join("")}</ol>`
      : `<p class="muted small">Nothing has run out yet. 🎉</p>`;
  }

  init();
})();
