document.body.addEventListener("htmx:afterSwap", function (event) {
    if (event.target.id !== "price-calendar") return;

    const days = document.querySelectorAll(".calendar-day");
    const checkInInput = document.getElementById("check-in");
    const checkOutInput = document.getElementById("check-out");

    if (!checkInInput || !checkOutInput) return;

    let checkIn = checkInInput.value;
    let checkOut = checkOutInput.value;

    days.forEach(day => {
        day.addEventListener("click", function () {
            // const calendar = document.getElementById("price-calendar");
            // const hint = calendar?.querySelector(".hint");

            const date = this.dataset.date;

            if (isBooked(date)) {
                return; // 🚫 block click
            }

            // 1️⃣ if not check_in → put it
            if (!checkIn) {
                checkIn = date;
                checkInInput.value = date;
            }

            // 2️⃣ if there is check_in, but no check_out
            else if (!checkOut) {
                if (date <= checkIn) {
                    // 🔄 reset (new check_in)
                    checkIn = date;
                    checkOut = "";
                    checkInInput.value = date;
                    checkOutInput.value = "";
                } else {
                    checkOut = date;
                    checkOutInput.value = date;
                }
            }

            // 3️⃣ if there are both → start new select
            else {
                checkIn = date;
                checkOut = "";
                checkInInput.value = date;
                checkOutInput.value = "";
            }

            // 🔥 trigger HTMX
            checkInInput.dispatchEvent(new Event("change"));
            checkOutInput.dispatchEvent(new Event("change"));
        });
    });
});

function isBooked(dateStr) {
    const date = new Date(dateStr);

    return window.BOOKED_RANGES.some(range => {
        const start = new Date(range.check_in);
        const end = new Date(range.check_out);

        return date >= start && date < end;
    });
}
