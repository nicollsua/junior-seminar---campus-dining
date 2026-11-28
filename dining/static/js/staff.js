/* Staff shift page: availability switches save instantly (no page reload). */
(function () {
  const table = document.getElementById("menu-table");
  if (!table) return;
  const token = document.querySelector('meta[name="csrf-token"]').content;

  table.addEventListener("change", async (e) => {
    const box = e.target.closest("input[data-entry]");
    if (!box) return;
    const row = box.closest("tr");
    box.disabled = true;
    try {
      const res = await fetch("/staff/menu/toggle", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": token },
        body: JSON.stringify({ entry_id: Number(box.dataset.entry), available: box.checked }),
      });
      if (!res.ok) throw new Error(res.status);
      row.classList.toggle("row-off", !box.checked);
      toast(box.checked ? "Marked as available ✅" : "Marked as ran out ❌");
    } catch (err) {
      box.checked = !box.checked;  // undo the switch if saving failed
      toast("Couldn't save. Are you still logged in?");
    } finally {
      box.disabled = false;
    }
  });
})();
