function huy_phieu(ma_phieu_dp) {
    if (confirm("Bạn có chắc chắn muốn huỷ?") === true) {
        fetch(`/nhan-vien/huy-phieu/${ma_phieu_dp}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            }
        })
        .then(res => res.json())
        .then(result => {
            if (result.message === "success") {
                alert("Huỷ phiếu thành công!");
                location.reload();
            } else {
                alert("Huỷ phiếu thất bại!");
            }
        });
    }
}


function cap_nhat_khach_den(ma_phieu_dp) {
    if (confirm("Khách đã đến?") === true) {
        fetch(`/nhan-vien/cap-nhat-khach-den/${ma_phieu_dp}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            }
        })
        .then(res => res.json())
        .then(result => {
            if (result.status === "success") {
                alert("Cập nhật thành công!");
                location.reload();
            } else {
                alert(result.mess);
            }
        });
    }
}

function tinh_tien_thua(){
console.log("đã chạy");
     let tienKhachDua = parseFloat( document.getElementById('tien-khach-dua').value.trim());

    let tienCan = parseFloat(document.getElementById('tien-can').value);

    let tienThua = document.getElementById('tien-thua');
    let tienThuaInput = document.getElementById('tien-thua-input');
    if (tienKhachDua < tienCan) {
        alert("Khách đưa thiếu " + (tienCan - tienKhachDua).toLocaleString('vi-VN'));
        tienThua.textContent = "";
        return;
    }
    else if (tienKhachDua === tienCan)
    {
        tienThua.textContent = "0";
        tienThuaInput.value=0;
        return;
    }
    tienThuaInput.value=tienKhachDua - tienCan
    tienThua.textContent = (tienThuaInput.value).toLocaleString("vi-VN");
}

function xac_nhan_ttt(ma_phieu_dp){
    if(confirm("Ban co chac chan thanh toan?")===true){
        if (!document.getElementById('tien-thua')) {
            if(document.getElementById('tien-tra-khach').value ===0)
            {   alert("Nhập tiền khách đưa")
                return
            }
        }
        let checkbox = document.getElementById("chuyen-khoan");
        let ck=0
         if (checkbox.checked) {
            ck=1
        }
        let tienThua=0
        let tienKhachDua=0
        if(document.getElementById('tien-thua-input').value)
        {
            tienThua= document.getElementById('tien-thua-input').value;
            tienKhachDua= parseInt(document.getElementById('tien-thua-input').value) + parseInt(document.getElementById('tien-tong').value);
        }
        else{
            tienKhachDua= document.getElementById('tien-tong').value
            console.log(tienThua)
        }
        fetch(`/nhan-vien/xac-nhan-ttt/${ma_phieu_dp}`,{
            method: "put",
            body: JSON.stringify({
                "tien_thua": parseInt(tienThua),
                "tien_khach_dua": parseInt(tienKhachDua),
                "tien_tong": parseInt(document.getElementById('tien-tong').value),
                "la_ck": ck,
                "ma_khach_hang":parseInt(document.getElementById('ma-khach-hang').value)
            }),
            headers: {
                "content-type": "application/json"
            }
        }).then(res => res.json()).then(data=>{
            if(data.message== "success"){
               alert("Thanh toán thành công")
                document.getElementById('chuyen').submit();
            }
            else{
                alert("Thanh toán thất bại, lỗi ở server")
            }
        })
        .catch(err => {
            console.error(err);
            alert("Có lỗi xảy ra khi gửi request")
        });
    }
}