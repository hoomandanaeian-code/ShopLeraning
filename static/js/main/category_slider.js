var swiper = new Swiper(".mySwiper", {
    slidesPerView: 3,       // number of cards visible
    spaceBetween: 30,       // spacing between slides
    loop: true,             // infinite loop
    pagination: {
        el: ".swiper-pagination",
        clickable: true,
    },
    navigation: {
        nextEl: ".swiper-button-next",
        prevEl: ".swiper-button-prev",
    },
    breakpoints: {
        320: {slidesPerView: 1, spaceBetween: 10},
        768: {slidesPerView: 2, spaceBetween: 20},
        1024: {slidesPerView: 3, spaceBetween: 30},
    }
});