document.body.addEventListener('openAmenityModal', function () {
  const modalEl = document.getElementById('amenityModal');
  const modal = new bootstrap.Modal(modalEl);
  modal.show();
});

document.body.addEventListener('amenityUpdated', function (evt) {
  console.log(evt.detail.amenity_id);
  console.log(evt.detail.icon);

  const modalEl = document.getElementById('amenityModal');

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
