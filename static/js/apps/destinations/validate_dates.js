function getBookedRanges() {
  return window.BOOKED_RANGES || [];
}

function parseDate(dateStr) {
  if (!dateStr || typeof dateStr !== "string") return null;

  const [y, m, d] = dateStr.split("-");
  return new Date(y, m - 1, d);
}

function isDateBooked(date) {
  const bookedRanges = getBookedRanges();

  return bookedRanges.some(range => {
    const start = parseDate(range.check_in);
    const end = parseDate(range.check_out);

    if (!start || !end) return false;

    return date >= start && date < end;
  });
}

function validateDates() {
  const form = document.getElementById("bookingForm");
  if (!form) return true;

  const checkIn = form.querySelector("[name='check_in']")?.value;
  const checkOut = form.querySelector("[name='check_out']")?.value;

  if (!checkIn || !checkOut) return true;

  let current = parseDate(checkIn);
  const end = parseDate(checkOut);

  while (current < end) {
    if (isDateBooked(current)) {
      const errorBox = document.getElementById("booking-error");

      if (errorBox) {
        errorBox.innerText = "Selected dates are not available";
        errorBox.classList.remove("d-none");
      }

      return false;
    }

    current.setDate(current.getDate() + 1);
  }

  const errorBox = document.getElementById("booking-error");
  if (errorBox) errorBox.classList.add("d-none");

  return true;
}

/**
 * 🔥 MAIN GLOBAL HOOK
 */
document.body.addEventListener("htmx:configRequest", function (e) {

  const form = e.target;

  if (!form || form.id !== "bookingForm") return;

  const ok = validateDates();

  if (!ok) {
    e.preventDefault();
    e.stopImmediatePropagation(); // 🔥 key moment

    console.log("REQUEST FULLY BLOCKED");
  }
});
