document.body.addEventListener("destinationCreated", function () {
    const container = document.getElementById("toast-container");

    const toast = document.createElement("div");
    toast.className = "toast align-items-center text-white bg-info border-0 show p-2";
    toast.role = "alert";

    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                Destination created successfully
            </div>
            <button type="button"
                    class="btn-close btn-close-white me-2 m-auto"
                    data-bs-dismiss="toast"></button>
        </div>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 5000);
});
