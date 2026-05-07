document.body.addEventListener("showHotelReviewToast", function (event) {
    const data = event.detail

    if (!data) return

    const container = document.getElementById("toast-container")

    const toast = document.createElement("div")
    toast.className = `toast align-items-center text-white bg-${data.type} border-0 show mb-2`

    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${data.message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto"
                    data-bs-dismiss="toast"></button>
        </div>
    `

    container.appendChild(toast)

    setTimeout(() => toast.remove(), 5000)
})
