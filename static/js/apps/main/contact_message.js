function contactSuccessMessage() {
  const message = document.querySelector(".success-message");
  const slot = document.getElementById("success-message-slot");

  if (message && slot) {
    setTimeout(() => {
      message.classList.add("fade-out");

      setTimeout(() => {
        slot.classList.remove("has-message");
        setTimeout(() => {
          message.remove();
          }, 400);
        }, 500);

      }, 5000);
  }
}
