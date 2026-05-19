document.addEventListener("DOMContentLoaded", () => {

    console.log("LIKES JS LOADED");

    document.addEventListener("click", async (e) => {

        const button = e.target.closest(".post-like-btn");

        if (!button) {
            return;
        }

        console.log("BUTTON CLICK");

        e.preventDefault();

        const url = button.dataset.url;

        try {

            const response = await fetch(url, {
                method: "POST",
                headers: {
                    "X-CSRFToken": getCookie("csrftoken"),
                    "X-Requested-With": "XMLHttpRequest",
                },
            });

            if (!response.ok) {
                return;
            }

            const data = await response.json();

            const likesCount = button.querySelector(".likes-count");

            likesCount.textContent = data.likes_count;

            if (data.is_liked) {
                button.classList.add("liked");
            } else {
                button.classList.remove("liked");
            }

        } catch (error) {
            console.error(error);
        }
    });
});


function getCookie(name) {

    let cookieValue = null;

    if (document.cookie && document.cookie !== "") {

        const cookies = document.cookie.split(";");

        for (let cookie of cookies) {

            cookie = cookie.trim();

            if (cookie.substring(0, name.length + 1) === (name + "=")) {

                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );

                break;
            }
        }
    }

    return cookieValue;
}
