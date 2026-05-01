document.body.addEventListener('openBookingNoteModal', function () {
  const modalEl = document.getElementById('bookingNoteModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('bookingNotesUpdated', function (evt) {
  console.log(evt.detail.booking_id);

  const modalEl = document.getElementById('bookingNoteModal');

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

document.body.addEventListener('bookingNotesDeleted', function (evt) {
  console.log(evt.detail.booking_id);

  const modalEl = document.getElementById('bookingDetailModal');

  const modal = bootstrap.Modal.getInstance(modalEl);
  if (modal) {
    modal.hide();
  }
});

function reindexBookingRows() {
    const tbody = document.getElementById("booking-table-body");
    const startIndex = parseInt(tbody.dataset.startIndex || "1");

    tbody.querySelectorAll("tr").forEach((row, i) => {
        const cell = row.querySelector(".row-index");
        if (cell) {
            cell.innerText = startIndex + i;
        }
    });
}

document.body.addEventListener("htmx:afterSwap", reindexBookingRows);
document.body.addEventListener("htmx:afterRequest", function (e) {
    if (e.detail.successful) {
        reindexBookingRows();   // 🔥 IMPORTANT for delete
    }
});
