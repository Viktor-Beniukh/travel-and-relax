document.addEventListener("htmx:afterSwap", function (event) {
    const btn = document.getElementById("show-booking-btn");
    const form = document.getElementById("booking-form-wrapper");
    const calendar = document.getElementById("price-calendar");

    if (!btn || !form || !calendar) return;

    // so as not to hang listener again
    if (btn.dataset.bound === "true") return;

    btn.dataset.bound = "true";

    btn.addEventListener("click", function () {
        // 1. show form
        form.classList.remove("d-none");

        // 2. show calendar
        calendar.classList.remove("d-none");

        // 3. hide button
        btn.style.display = "none";

        // 4. force HTMX refresh calendar (important)
        htmx.trigger(calendar, "revealed");
    });
});
