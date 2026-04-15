// carousel-init.js — for all carousels
function initBootstrapCarousels() {
    const carousels = document.querySelectorAll('.carousel');
    carousels.forEach((carousel) => {
        new bootstrap.Carousel(carousel);
    });
}

// Reviews carousel init
function initTestimonialCarousel() {
    $(".testimonial-carousel").each(function () {
        const $carousel = $(this);

        if ($carousel.hasClass("owl-loaded")) {
            $carousel.trigger("destroy.owl.carousel");
            $carousel.removeClass("owl-loaded");
            $carousel.find(".owl-stage-outer").children().unwrap();
        }

        $carousel.owlCarousel({
            autoplay: true,
            smartSpeed: 1500,
            margin: 30,
            dots: true,
            loop: true,
            center: true,
            responsive: {
                0: { items: 1 },
                576: { items: 1 },
                768: { items: 2 },
                992: { items: 3 }
            }
        });
    });
}

// Call after loading the page
document.addEventListener("DOMContentLoaded", function () {
    initBootstrapCarousels();
    initTestimonialCarousel();
});

// Call after HTMX swap
document.body.addEventListener("htmx:afterSwap", function (evt) {
    const targetId = evt.detail.target.id;

    if (targetId === "main-content") {
        initBootstrapCarousels();
        initTestimonialCarousel();
    }

    if (targetId === "review-info-block") {
        initTestimonialCarousel();
    }
});
