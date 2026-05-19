function render(cart) {
    const container = document.querySelector('.service-list');
    container.innerHTML = '';

    if (!cart || cart.length === 0) {
        container.innerHTML = `
            <div class="text-center">
                <p class="text-muted">Chưa có dịch vụ nào trong giỏ</p>
            </div>`;
        return;
    }

    cart.forEach(item => {
        container.innerHTML += `
        <div class="service-item d-flex align-items-center mb-3 border-bottom pb-2"
            id="cart-item-${item.ma_dich_vu}">
            <img src="${item.anh_dich_vu}"
                 style="width:50px;height:50px;object-fit:cover;border-radius:5px">

            <div class="item-details flex-grow-1 ms-3">
                <p class="item-name mb-0" style="font-weight:bold;font-size:14px">
                    ${item.ten_dich_vu}
                </p>
                <input type="number"
                       id="product${item.ma_dich_vu}"
                       class="form-control form-control-sm mt-1"
                       style="width:60px"
                       min="1" max="${item.ton_kho}"
                       value="${item.so_luong}"
                       onchange="updateTotal()">
            </div>

            <div class="text-end">
                <p class="item-price mb-1" data-price="${item.gia_niem_yet}">
                    ${item.gia_niem_yet.toLocaleString()} đồng
                </p>
                <button class="btn text-danger btn-delete"
                        onclick="xoa_dv(${item.ma_dich_vu})">
                    <i class="fa fa-trash"></i>
                </button>
            </div>
        </div>`;
    });

    updateTotal();
}

function updateTotal() {
    let total = 0;
    const items = document.querySelectorAll('.service-item');

    items.forEach(item => {
        const price = parseInt(item.querySelector('.item-price').dataset.price);
        const quantity = parseInt(item.querySelector('input[type="number"]').value);
        total += price * quantity;
    });

    const totalDisplay = document.getElementById('cart-total');
    if (totalDisplay) {
        totalDisplay.innerText = total.toLocaleString('vi') + " đồng";
    }
}

function updateBadge(n) {
    const badge = document.querySelector('.cart-floating-btn .badge');
    if (!badge) return;

    if (n > 0) {
        badge.innerText = n;
        badge.style.display = 'inline-block';
    }
    else {
        badge.style.display = 'none';
    }
}

function them_dv(ma_dich_vu, tk) {
    let div = document.getElementById(`product${ma_dich_vu}`);
    let sl = div ? parseInt(div.value) : 0;
    if (sl >= tk) {
        alert("Số lượng của sản phẩm này đã đạt tối đa!")
        return
    }
    fetch("api/goi-dv", {
     method: "post",
     body: JSON.stringify({
         "ma_dich_vu": ma_dich_vu,
         "so_luong": 1
     }),
     headers: {
        "content-type": "application/json"
    }
    })
    .then(res => res.json())
    .then(result => {
        if (result.success) {
            updateBadge(result.count)
            render(result.cart)
        }
    })
}

function xoa_dv(ma_dich_vu){
    if(confirm("Xoá dịch vụ này?")===true) {
        fetch(`api/goi-dv/${ma_dich_vu}`,{
            method: "delete",
            headers: {
                "content-type": "application/json"
            }
        })
        .then(res => res.json())
        .then(result => {
            if (result.message === "success") {
                const itemDiv = document.getElementById(`cart-item-${ma_dich_vu}`);
                itemDiv.remove();
                updateTotal();
                updateBadge(document.querySelectorAll('.service-item').length);
            }
        })
    }
}

function xoa_het(){
    if(confirm("Xoá tất cả?")===true) {
        fetch("/api/xoa-het-dv",{
            method: "delete",
            headers: {
                "content-type": "application/json"
            }
        })
        .then(res => res.json())
        .then(result => {
            if (result.message === "success") {
                const items = document.querySelectorAll(".service-item");
                items.forEach(item => item.remove());
                updateTotal();
                updateBadge();
                alert("Xoá danh sách thành công!");
            }
        })
    }
}

function luu_ct_dv(phong_c) {
    if (!phong_c || phong_c === "") {
        alert("Vui lòng chọn phòng đang sử dụng trước khi xác nhận!");
        return;
    }
    if(confirm("Xác nhận gọi?")===true) {
        fetch("/api/phieu-ct-dv", {
            method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify ({
                    phong: phong_c
                })
        })
        .then(res => res.json())
        .then(result => {
            if (result.message === "success") {
                alert("Gọi thành công! Nhân viên sẽ mang lên ngay cho quý khách!");
                location.reload();
            }
            else {
                alert(result.message);
            }
        })
    }
}

document.addEventListener('DOMContentLoaded', function() {
    updateBadge(document.querySelectorAll('.service-item').length)
    updateTotal()
});



