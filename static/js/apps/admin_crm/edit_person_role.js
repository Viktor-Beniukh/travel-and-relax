document.body.addEventListener('openRoleModal', function () {
  const modalEl = document.getElementById('roleModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('roleUpdated', function (evt) {
  console.log(evt.detail.person_id);
  console.log(evt.detail.text);

  const modalEl = document.getElementById('roleModal');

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
