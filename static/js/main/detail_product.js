function add_review_btn(){
    const review_div = document.getElementById('review-body')
    const review_btn = document.getElementById('review-btn')
    review_div.classList.toggle('d-none')
    if (review_div.classList.contains('d-none')){
        review_btn.innerText = 'Add Your Review'
    }else {
        review_btn.innerText = 'Close Review'
    }

}