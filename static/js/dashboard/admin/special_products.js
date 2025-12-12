function search_product() {
    $('#product_select').select2({
        placeholder: 'Please Select Product.',
        minimumInputLength: 2,
        ajax: {
            url: searchProductUrl,
            dataType: 'json',
            delay: 500,
            cache: true,
            data: function (params) {
                return {
                    q: params.term
                };
            },
            processResults: function (data) {
                return {
                    results: data
                };
            }
        }
    });
}

$(document).ready(function (){
    search_product()
});














