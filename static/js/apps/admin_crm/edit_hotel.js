function reindexHotelsRows() {
    const tbody = document.getElementById("hotel-table-body");
    const startIndex = parseInt(tbody.dataset.startIndex || "1");

    tbody.querySelectorAll("tr").forEach((row, i) => {
        const cell = row.querySelector(".row-index");
        if (cell) {
            cell.innerText = startIndex + i;
        }
    });
}

document.body.addEventListener("htmx:afterSwap", reindexHotelsRows);
document.body.addEventListener("htmx:afterRequest", function (e) {
    if (e.detail.successful) {
        reindexHotelsRows();   // 🔥 IMPORTANT for delete
    }
});
