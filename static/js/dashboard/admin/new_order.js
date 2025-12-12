function addOrderItem() {
    const container = document.getElementById("orderItemsContainer");

    const row = document.createElement("div");
    row.className = "row mt-3 align-items-end";

    row.innerHTML = `
        <div class="col-md-4">
            <label>Order Item</label>
            <input type="text" class="form-control" name="orderItem[]" placeholder="Enter Order Item...">
        </div>

        <div class="col-md-3">
            <label>Quantity</label>
            <input type="number" class="form-control" name="orderQuantity[]" min="1" placeholder="Enter Quantity...">
        </div>

        <div class="col-md-3">
            <label>Price</label>
            <input type="text" class="form-control" name="orderPrice[]" placeholder="Enter Price...">
        </div>

        <div class="col-md-2">
            <button type="button" class="btn btn-danger mt-4" onclick="removeOrderItem(this)">Remove</button>
        </div>
    `;

    container.appendChild(row);
}

window.removeOrderItem = function (button) {
    const row = button.closest(".row");
    if (row) {
        row.remove();
    }
};


function search_customer() {
    $('#customer-name').select2({
        placeholder: 'Search Customer.',
        minimumInputLength: 2,

        ajax: {
            url: searchCustomerUrl,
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


function search_product() {
    $('.product-select').select2({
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
    search_customer()
});