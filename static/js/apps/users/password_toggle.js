document.addEventListener("click", function (e) {
  const toggleButton = e.target.closest(".password-toggle");

  if (!toggleButton) return;

  const targetId = toggleButton.dataset.target;
  const input = document.getElementById(targetId);
  const icon = toggleButton.querySelector("i");

  if (!input) return;

  if (input.type === "password") {
    input.type = "text";
    icon.classList.remove("fa-eye");
    icon.classList.add("fa-eye-slash");
    toggleButton.setAttribute("aria-label", "Hide password");
  } else {
    input.type = "password";
    icon.classList.remove("fa-eye-slash");
    icon.classList.add("fa-eye");
    toggleButton.setAttribute("aria-label", "Show password");
  }
});
