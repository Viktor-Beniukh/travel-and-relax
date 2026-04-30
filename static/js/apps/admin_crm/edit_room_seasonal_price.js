document.body.addEventListener('openSeasonalModal', function () {
  const modalEl = document.getElementById('seasonalModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('seasonalUpdated', function (evt) {
  console.log(evt.detail.seasonal_id);
  console.log(evt.detail.icon);

  const modalEl = document.getElementById('seasonalModal');

  modalEl.addEventListener('hidden.bs.modal', function () {
    // remove focus from any element
    if (document.activeElement) {
      document.activeElement.blur();
    }
  });

  const modal = bootstrap.Modal.getInstance(modalEl);
  if (modal) {
    modal.hide();
  }
});

function reindexRoomSeasonalRows() {
    const tbody = document.getElementById("seasonal-table-body");
    const startIndex = parseInt(tbody.dataset.startIndex || "1");

    tbody.querySelectorAll("tr").forEach((row, i) => {
        const cell = row.querySelector(".row-index");
        if (cell) {
            cell.innerText = startIndex + i;
        }
    });
}

document.body.addEventListener("htmx:afterSwap", reindexRoomSeasonalRows);
document.body.addEventListener("htmx:afterRequest", function (e) {
    if (e.detail.successful) {
        reindexRoomSeasonalRows();   // 🔥 IMPORTANT for delete
    }
});
