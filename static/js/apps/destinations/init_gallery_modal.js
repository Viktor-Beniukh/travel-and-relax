let images = [];
let currentIndex = 0;

function collectImages() {
  images = [];
  document.querySelectorAll("[data-img]").forEach(img => {
    images.push(img.dataset.img);
  });
}

function showImage(index) {
  const modalImage = document.getElementById("modalImage");

  if (!images.length) return;

  if (index < 0) index = images.length - 1;
  if (index >= images.length) index = 0;

  currentIndex = index;
  modalImage.src = images[currentIndex];
}

document.body.addEventListener("click", function (e) {

  if (e.target.closest("#nextBtn")) {
    showImage(currentIndex + 1);
    return;
  }

  if (e.target.closest("#prevBtn")) {
    showImage(currentIndex - 1);
    return;
  }

  const img = e.target.closest("[data-img]");
  if (!img) return;

  collectImages();

  currentIndex = images.indexOf(img.dataset.img);
  if (currentIndex === -1) currentIndex = 0;

  const modalElement = document.getElementById("imageModal");
  let modal = bootstrap.Modal.getInstance(modalElement);

  if (!modal) modal = new bootstrap.Modal(modalElement);

  showImage(currentIndex);
  modal.show();
});
