document.addEventListener("htmx:afterSwap", function (event) {
    const btn = document.getElementById("show-booking-btn");
    const form = document.getElementById("booking-form-wrapper");

    if (!btn || !form) return;

    // so as not to hang listener again
    if (btn.dataset.bound === "true") return;

    btn.dataset.bound = "true";

    btn.addEventListener("click", function () {
        form.classList.remove("d-none");
        btn.style.display = "none";
    });
});
