function initCalendarHandlers() {
    const days = document.querySelectorAll(".calendar-day");
    const checkInInput = document.getElementById("check-in");
    const checkOutInput = document.getElementById("check-out");

    if (!checkInInput || !checkOutInput) return;

    days.forEach(day => {
        // 🔥 remove old handler trick
        const newDay = day.cloneNode(true);
        day.parentNode.replaceChild(newDay, day);

        newDay.addEventListener("click", function () {

            const date = this.dataset.date;

            if (isBooked(date)) return;

            let checkIn = checkInInput.value;
            let checkOut = checkOutInput.value;

            if (!checkIn || (checkIn && checkOut)) {
                checkInInput.value = date;
                checkOutInput.value = "";
            }
            else if (!checkOut) {

                if (date <= checkIn) {
                    checkInInput.value = date;
                    checkOutInput.value = "";
                } else {
                    checkOutInput.value = date;
                }
            }

            checkInInput.dispatchEvent(new Event("change"));
            checkOutInput.dispatchEvent(new Event("change"));

            toggleBookButton();
        });
    });

    toggleBookButton();
}

function toggleBookButton() {
    const btn = document.getElementById("book-now-btn");
    const checkInInput = document.getElementById("check-in");
    const checkOutInput = document.getElementById("check-out");

    if (!btn || !checkInInput || !checkOutInput) return;

    const checkIn = checkInInput.value;
    const checkOut = checkOutInput.value;

    btn.disabled = !(checkIn && checkOut);
}

function isBooked(dateStr) {
    const date = new Date(dateStr);

    return window.BOOKED_RANGES.some(range => {
        const start = new Date(range.check_in);
        const end = new Date(range.check_out);

        return date >= start && date < end;
    });
}

document.body.addEventListener("htmx:afterSwap", function (event) {
     // 1️⃣ PRICE CALENDAR LOGIC
    if (event.target.id === "price-calendar") {
        initCalendarHandlers();
        toggleBookButton();
    }

    // 2️⃣ BOOKING FORM LOGIC
    if (event.target.id === "booking-form-wrapper") {
        toggleBookButton();
    }
});
