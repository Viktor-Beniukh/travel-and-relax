document.body.addEventListener('openCountryModal', function () {
  const modalEl = document.getElementById('countryModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('countryUpdated', function (evt) {
  console.log(evt.detail.country_id);
  console.log(evt.detail.code);

  const modalEl = document.getElementById('countryModal');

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
