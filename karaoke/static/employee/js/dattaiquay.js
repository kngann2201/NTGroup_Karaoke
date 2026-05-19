function TimSo() {
    const sdtInput = document.getElementById('sdt-input');
    const num = sdtInput.value.trim();
    if (!num) {
        alert("Vui lòng nhập số điện thoại");
        return;
    }
    fetch('/dtq/tim-so', {
        method: "POST",
        body: JSON.stringify({
            num: num
        }),
        headers: {
            "Content-Type": "application/json"
        }
    })
    .then(res => res.json())
    .then(data => {
        let t = document.getElementById('ten-khach');
        if (data.status === true) {
            t.value = data.khach.ten;
            tkKhach = 1;
            soDienThoai.textContent = num;
        } else {
            t.value = "";
            tkKhach = 0;
            if(data.ton_tai === false)
                soDienThoai.textContent = num;
            else
            {
                soDienThoai.textContent=""
                alert(data.mess)
            }
        }
        sdtInput.value="";
    })
}

function changeSoLuong() {
    soLuongHienTT.textContent = soNguoiInput.value + ' người';
}

function changeLoaiPhong() {
    updateToiDaNguoi();
}

function updateToiDaNguoi() {
    if (!loaiPhongInput || !loaiPhongInput.selectedOptions.length) return;
    let selectedOption = loaiPhongInput.selectedOptions[0];
    if (!selectedOption) return;
    let sltdNguoi = parseInt(selectedOption.dataset.sucChua);
    soNguoiInput.max = sltdNguoi;
    if (parseInt(soNguoiInput.value || 0) > sltdNguoi) {
        soNguoiInput.value = sltdNguoi;
    }
    if (!soNguoiInput.value) {
        soNguoiInput.value = 1;
    }
    giaPhongData = [];
    layGiaPhongTheoLoai(loaiPhongInput.value);
    soLuongHienTT.textContent = soNguoiInput.value + ' người';
    loaiHienTT.textContent = loaiPhongInput.options[loaiPhongInput.selectedIndex].text;
}

function layGiaPhongTheoLoai(maLoaiPhong) {
    fetch('/dpt/gia-phong/all', {
        method: 'POST',
        body: JSON.stringify({
            "ma_loai_phong": maLoaiPhong
        }),
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(res => res.json())
    .then(data=> {
        if (data.message === "False") {
            alert("Không có giá phòng cho loại này!");
            giaPhongData = [];
        }
        else {
            giaPhongData = data;
        }
    });
}

function tinhTienPhong() {
    if (!giaPhongData.length) return;
    let timeBD = gioBatDauInput.split(':').map(Number);
    let timeKT = gioKetThucInput.split(':').map(Number);
    let gioBD = timeBD[0] + timeBD[1] / 60;
    let gioKT = timeKT[0] + timeKT[1] / 60;
    let khung = [
        { start: 0, end: 6 },
        { start: 6, end: 18 },
        { start: 18, end: 24 }
    ];
    let tongTien = 0;
    for (let k of khung) {
        let start = Math.max(k.start, gioBD);
        let end = Math.min(k.end, gioKT);
        if (end > start) {
            k.end = k.end === 24 ? 0 : k.end;
            let khungInfo = giaPhongData.find(d =>
                       parseInt(d.gio_bat_dau.split(':')[0]) === k.start &&
                       parseInt(d.gio_ket_thuc.split(':')[0]) === k.end
            );
            if (khungInfo) {
                let gia = parseInt(khungInfo.gia_phong);
                if (thuDatInput.getDay() === 0 || thuDatInput.getDay() === 6) gia = Math.round(gia * 1.2);
                tongTien += gia * (end - start);
            }
        }
    }
    tamTinhInput=tongTien;
}

function timPhong() {
    if(parseInt(thoiLuongInput.value)===0) {
        alert('Vui lòng kiểm tra thời lượng!');
        return
    };
    tinhGioKetThuc()
    console.log(gioBatDauInput)
    fetch('/dtq/tim-phong', {
        method: 'POST',
        body: JSON.stringify({
            'ma_loai_phong_c': loaiPhongInput.value,
            'thoi_luong': thoiLuongInput.value,
            "gio_bat_dau": gioBatDauInput
        }),
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(res => res.json())
    .then(result => {
        if (result.success) {
            hienThiDanhSachPhong(result.phong_trong);
//            phong_trong = result.phong_trong;
        }
    })
}

function hienThiDanhSachPhong(danhSach) {
    containerT= document.getElementById('phong-grid-id'),
    sp = document.getElementById('so-phong-trong'),
    containerT.innerHTML='';
    if (!danhSach) {
        sp.textContent= 'Chưa tìm';
        return;
    }
    else if (danhSach.length === 0) {
        sp.innerHTML= '0 phòng trống';
    }else
    {
        sp.innerHTML= danhSach.length + ' phòng trống';
        danhSach.forEach(item => {
            const div = document.createElement('div');
            div.className = 'phong-box ' + (item.is_busy ? 'phong-busy' : 'phong-free');
            div.textContent = item.phong.ten_phong;
            if (!item.is_busy) {
                div.dataset.tenPhong = item.phong.ten_phong;
                div.dataset.maPhong = item.phong.ma_phong;
                div.addEventListener('click', () => {
                    chonPhong(div, div.dataset.tenPhong, div.dataset.maPhong);
                });
            }
            containerT.appendChild(div);
        });
    }
    phongGrid.appendChild(containerT);
}

function chonPhong(el, tenPhong, maPhong) {
    maPhongInput.value = maPhong;
    phongDaChonHienTT.textContent = tenPhong;
    let allPhong = document.querySelectorAll('.phong-box');
    allPhong.forEach(item =>  {
        item.classList.remove('active');
    });
    el.classList.add('active');
}

function xacNhanDatPhong() {
    if (!maPhongInput.value) {
        alert('Vui lòng chọn phòng!');
        return;
    }
    if (soDienThoai.textContent==="") {
            alert('Vui lòng nhập số diện thoại!');
           return;
    }
    tinhTienPhong();
    if(confirm("Co chac chan dat phong?")===true){
        fetch('/dtq/xac-nhan', {
            method: 'post',
            body: JSON.stringify({
                'ma_phong': maPhongInput.value,
                'so_luong':parseInt(soLuongHienTT.textContent),
                'thoi_luong':thoiLuongInput.value,
                'tt_tkt':parseInt(tkKhach),
                'ten_khach':document.getElementById('ten-khach').value,
                'sdt': soDienThoai.textContent,
                'tien_tam_tinh': tamTinhInput,
                'gio_bat_dau':gioBatDauInput
            }),
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(res => res.json())
        .then(result => {
            alert(result.mess)
            if(result.status == true)
               {{url}}
        })
    }
}

function huyDatPhong() {
    if(confirm("Co chac chan huy?")===true){
        fetch('dpt/huy',{
            method: "delete",
            headers: {
                "content-type": "application/json"
            }
        }).then(res => res.json()).then(data=>{
            if(data.message==="True"){
                location.reload();
            }
        })
    }
}

function tinhGioKetThuc() {
    let thoiLuong = parseInt(thoiLuongInput.value);
    let maxThoiLuong = parseInt(thoiLuongInput.max);
    if (thoiLuong > maxThoiLuong) {
        thoiLuong = maxThoiLuong;
        thoiLuongInput.value = maxThoiLuong;
    }
    let ngay=new Date();
    let h= ngay.getHours();
    let m= ngay.getMinutes()+5;
    if (m >= 60) {
        h += 1;
        m = m % 60;
    }
    let tongPhut = h * 60 + m + thoiLuong * 60;
    if (tongPhut > 1440) {
        tongPhut = 1440;
        thoiLuong = Math.floor((1440 - (h * 60 + m)) / 60);
        thoiLuongInput.value = thoiLuong;
        thoiLuongInput.max = thoiLuong;
    }
    let gioKT = Math.floor(tongPhut / 60);
    let phutKT = tongPhut % 60;
    gioBatDauInput = String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0')
    if (gioKT === 24) {
        gioKT=0;
        gioKetThucInput = String(gioKT).padStart(2, '0') + ':' + String(phutKT).padStart(2, '0');
        tinhTienPhong(gioBatDauInput, "24:00", thuDatInput);
    }else
    {
        gioKetThucInput = String(gioKT).padStart(2, '0') + ':' + String(phutKT).padStart(2, '0');
        tinhTienPhong(gioBatDauInput, gioKetThucInput, thuDatInput);
    }

    thoiLuongHienTT.textContent = thoiLuong + ' giờ';
    hienThiDanhSachPhong();
}

function khoiTaoDatPhongTruoc() {
    updateToiDaNguoi();
    hienThiDanhSachPhong();
}

document.addEventListener('DOMContentLoaded', function() {
    tkKhach = 0;
    soDienThoai = document.getElementById('sdt-text');
    loaiPhongInput = document.getElementById('loai-phong-input');
    soNguoiInput = document.getElementById('so-nguoi-input');
    gioBatDauInput ="";
    thoiLuongInput = document.getElementById('thoi-luong-input');
    gioKetThucInput = "";
    thuDatInput = new Date();
    tamTinhInput = 0;
    maPhongInput = document.getElementById('ma-phong-input');
    loaiHienTT = document.getElementById('loai-tt');
    soLuongHienTT = document.getElementById('so-luong');
    thoiLuongHienTT = document.getElementById('thoi-luong');
    phongDaChonHienTT = document.getElementById('phong-da-chon');
    phongGrid = document.getElementById('phong-grid');
    khoiTaoDatPhongTruoc();
    let messInput = document.getElementById('mess');
    if (messInput.value != "") {
        alert(messInput.value);
    }
});