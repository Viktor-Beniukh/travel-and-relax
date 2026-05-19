document.body.addEventListener('openCommentModal', function () {
  const modalEl = document.getElementById('commentModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('commentUpdated', function (evt) {
  console.log(evt.detail.comment_id);

  const modalEl = document.getElementById('commentModal');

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
