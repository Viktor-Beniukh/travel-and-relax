document.body.addEventListener("subscriptionChanged", function (event) {
    const data = event.detail;

    const toast = document.createElement("div");
    toast.className = "toast align-items-center text-white bg-info border-0 show shadow-lg mb-2";

    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body w-100 text-center">
                ${data.message}
            </div>
        </div>
    `;

    const container = document.getElementById("toast-container");

    if (!container) return;

    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
});
