//function huy_phieu(ma_phieu_dp) {
//    if (confirm("Bạn có chắc chắn muốn huỷ?")===true) {
//        fetch(`huy-phong/${ma_phieu_dp}`, {
//            method: "put",
//            headers: {
//                "content-type": "application/json"
//            }
//        })
//        .then(res => res.json())
//        .then(result => {
//            if (result.message === "success") {
//                const itemDiv = document.getElementById(`phieu_dat${ma_phieu_dp}`);
//                itemDiv.remove();
//                location.reload();
//            }
//        })
//    }
//}

function huy_phieu(ma_phieu_dp) {
    if (confirm("Bạn có chắc chắn muốn hủy để hoàn tiền?") === true) {
        fetch(`/pay/refund/${ma_phieu_dp}`, {
            method: "put",
            headers: {
                "Content-Type": "application/json"
            }
        })
        .then(res => res.json())
        .then(result => {
            if (result.status === "success") {
                alert(result.message)
                const itemDiv = document.getElementById(`phieu_dat${ma_phieu_dp}`);
                itemDiv.remove();
                location.reload();
            }
            else{
                alert(result.message);
            }
        });
    }
}