document.body.addEventListener('openRoomNoteModal', function () {
  const modalEl = document.getElementById('roomNoteModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('roomNotesUpdated', function (evt) {
  console.log(evt.detail.room_id);

  const modalEl = document.getElementById('roomNoteModal');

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
