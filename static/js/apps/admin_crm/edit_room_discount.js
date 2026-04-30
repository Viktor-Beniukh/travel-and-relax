document.body.addEventListener('openDiscountModal', function () {
  const modalEl = document.getElementById('discountModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('discountUpdated', function (evt) {
  console.log(evt.detail.discount_id);
  console.log(evt.detail.icon);

  const modalEl = document.getElementById('discountModal');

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

function reindexRoomDiscountRows() {
    const tbody = document.getElementById("discount-table-body");
    const startIndex = parseInt(tbody.dataset.startIndex || "1");

    tbody.querySelectorAll("tr").forEach((row, i) => {
        const cell = row.querySelector(".row-index");
        if (cell) {
            cell.innerText = startIndex + i;
        }
    });
}

document.body.addEventListener("htmx:afterSwap", reindexRoomDiscountRows);
document.body.addEventListener("htmx:afterRequest", function (e) {
    if (e.detail.successful) {
        reindexRoomDiscountRows();   // 🔥 IMPORTANT for delete
    }
});
