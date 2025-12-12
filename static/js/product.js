document.addEventListener('DOMContentLoaded', function () {
    const toggle_btn = document.getElementById('mobile-filter-products')
    const close_filter = document.getElementById('close-filter')
    const filter_section = document.getElementById('filter-section')

    toggle_btn.addEventListener('click', function () {
        filter_section.classList.add('active')
        toggle_btn.classList.add('d-none')
    })
    close_filter.addEventListener('click', function () {
        filter_section.classList.remove('active')
        toggle_btn.classList.remove('d-none')
    })
})