document.body.addEventListener('openDestinationModal', function () {
  const modalEl = document.getElementById('destinationModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('destinationUpdated', function (evt) {
  console.log(evt.detail.amenity_id);
  console.log(evt.detail.icon);

  const modalEl = document.getElementById('destinationModal');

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

function reindexRows() {
    const tbody = document.getElementById("destination-table-body");
    const startIndex = parseInt(tbody.dataset.startIndex || "1");

    tbody.querySelectorAll("tr").forEach((row, i) => {
        const cell = row.querySelector(".row-index");
        if (cell) {
            cell.innerText = startIndex + i;
        }
    });
}

document.body.addEventListener("htmx:afterSwap", reindexRows);
document.body.addEventListener("htmx:afterRequest", function (e) {
    if (e.detail.successful) {
        reindexRows();   // 🔥 IMPORTANT for delete
    }
});
