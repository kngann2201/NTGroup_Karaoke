


function luuSession() {
    fetch('/dpt/luu-session', {
        method: 'post',
        body: JSON.stringify({
            'ngay_dat_c': ngayDatInput.value,
            'ma_loai_phong': loaiPhongInput.options[loaiPhongInput.selectedIndex].value,
            'gio_bat_dau': gioBatDauInput.value,
            'thoi_luong': thoiLuongInput.value,
            'so_nguoi': soNguoiInput.value,
            'tam_tinh':tamTinhInput.value,
            'gio_ket_thuc':gioKetThucInput.value
        }),
        headers: {
            'Content-Type': 'application/json'
        }
    }).then(res => res.json()).then(data=>{
//        console.log(data);
    })
}

function khoiTaoLich() {
    let ngayBanDau = new Date();
    ngayHienTai = new Date();
    ngayHienTai.setHours(0, 0, 0, 0);
    thangHienTai = ngayBanDau.getMonth();
    namHienTai = ngayBanDau.getFullYear();
    ngayDaChon = ngayBanDau.getDate();
    thangDaChon = ngayBanDau.getMonth();
    namDaChon = ngayBanDau.getFullYear();

    if (ngayDatInput && ngayDatInput.value) {
        let parts = ngayDatInput.value.split('/');
        if (parts.length === 3) {
            ngayDatTB = new Date(parts[2], parts[1] - 1, parts[0]);
            ngayDaChon = ngayDatTB.getDate();
            thangDaChon = ngayDatTB.getMonth();
            namDaChon = ngayDatTB.getFullYear();
            thangHienTai = thangDaChon;
            namHienTai = namDaChon;
        }
    }
    taiLich();
}

function taiLich() {
    if (!lichGrid || !lichHienTT) return;
    lichHienTT.textContent = tenCacThang[thangHienTai] + ' năm ' + namHienTai;
    let dayHeaders = Array.from(lichGrid.children).slice(0, 7);
    lichGrid.innerHTML = '';
    dayHeaders.forEach(header => lichGrid.appendChild(header));

    let ngayDauThang = new Date(namHienTai, thangHienTai, 1);
    let thuDauThang = ngayDauThang.getDay();
    let cacNgays = new Date(namHienTai, thangHienTai + 1, 0).getDate();
    for (let i = 0; i < thuDauThang; i++) {
        let emptyElement = document.createElement('div');
        emptyElement.classList.add('empty-day');
        lichGrid.appendChild(emptyElement);
    }
    for (let day = 1; day <= cacNgays; day++) {
        let phanTuNgay = document.createElement('div');
        phanTuNgay.classList.add('day-number');
        phanTuNgay.textContent = day;
        let dayDate = new Date(namHienTai, thangHienTai, day);
        dayDate.setHours(0, 0, 0, 0);
        if (dayDate < ngayHienTai) {
            phanTuNgay.classList.add('disabled-day');
        }
        else {
            phanTuNgay.addEventListener('click', () => {
                selectlichDay(day);
            });
        }
        if (day === ngayDaChon && thangHienTai === thangDaChon && namHienTai === namDaChon) {
            phanTuNgay.classList.add('selected');
            let selectedDateStr = day + '/' + (thangHienTai + 1) + '/' + namHienTai;
            ngayDatInput.value = selectedDateStr;
            ngayDatHienTT.textContent = selectedDateStr;
            ngayDatTB = new Date(namHienTai, thangHienTai, day);
            let weekDay = ngayDatTB.getDay();
            thuDatInput.value = (weekDay === 0 || weekDay === 6);
        }
        lichGrid.appendChild(phanTuNgay);
    }
}

function selectlichDay(day) {
    let oldSelected = lichGrid.querySelector('.selected');
    if (oldSelected) {
        oldSelected.classList.remove('selected');
    }
    event.target.classList.add('selected');
    ngayDaChon = day;
    thangDaChon = thangHienTai;
    namDaChon = namHienTai;
    ngayDatTB = new Date(namHienTai, thangHienTai, day);
    thuDatInput.value = (ngayDatTB.getDay() === 0 || ngayDatTB.getDay() === 6);
    let selectedDateStr = day + '/' + (thangHienTai + 1) + '/' + namHienTai;
    ngayDatInput.value = selectedDateStr;
    ngayDatHienTT.textContent = selectedDateStr;
    hienThiGiaPhong(thuDatInput.value);
    tinhTienPhong(gioBatDauInput.value, gioKetThucInput.value, thuDatInput.value);
    capNhatGioBatDauMin();
    luuSession();
}

function changelichMonth(delta) {
    thangHienTai += delta;
    if (thangHienTai > 11) {
        thangHienTai = 0;
        namHienTai++;
    } else if (thangHienTai < 0) {
        thangHienTai = 11;
        namHienTai--;
    }
    taiLich();
}

function changeSoLuong() {
    soLuongHienTT.textContent = soNguoiInput.value + ' người';
    luuSession();
}

function changeLoaiPhong() {
    updateToiDaNguoi();
    tinhTienPhong(gioBatDauInput.value, gioKetThucInput.value, thuDatInput.value);
    luuSession();
}

function updateToiDaNguoi() {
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
        hienThiGiaPhong(thuDatInput.value);
    });
}

function hienThiGiaPhong(thuDatInput) {
    let rows = document.querySelectorAll('.gia-phongs');
    rows.forEach(row => {
        let startH = parseInt(row.dataset.start);
        let endH = parseInt(row.dataset.end);
        let khung = giaPhongData.find(d =>
             parseInt(d.gio_bat_dau.split(':')[0]) === startH &&
             parseInt(d.gio_ket_thuc.split(':')[0]) === endH
        );
        let priceSpan = row.querySelector('span');
        if (khung) {
            let gia = parseInt(khung.gia_phong);
            if (thuDatInput === "true") gia = Math.round(gia * 1.2);
            priceSpan.textContent = gia.toLocaleString() + ' đ';
            row.style.HienTT = 'flex';
        } else {
            priceSpan.textContent = '0 đ';
        }
    });
}

function tinhTienPhong(gioBatDauInput, gioKetThucInput, thuDatInput) {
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
                if (thuDatInput === "true") gia = Math.round(gia * 1.2);
                tongTien += gia * (end - start);
            }
        }
    }
    tamTinhInput.value=parseInt(tongTien*1.1);
    tamTinhHienTT.textContent = (tongTien*1.1).toLocaleString() + ' đ';
    luuSession();
}

function lamTron15Phut(h, m) {
    m = 15 * Math.ceil(m / 15);
    if (m === 60) {
        m = 0;
        h = (h + 1) % 24;
    }
    return [
        String(h).padStart(2, '0'),
        String(m).padStart(2, '0')
    ];
}

function testGBD() {
    if (!gioBatDauInput.value) return;
    let [h, m] = gioBatDauInput.value.split(':').map(Number);
    let [hStr, mStr] = lamTron15Phut(h, m);
    gioBatDauInput.value = hStr + ':' + mStr;
    if (gioBatDauInput.min && gioBatDauInput.value < gioBatDauInput.min) {
        gioBatDauInput.value = gioBatDauInput.min;
    }
    luuSession();
//    tinhTienPhong(gioBatDauInput.value, gioKetThucInput.value, thuDatInput.value);
}

function capNhatGioBatDauMin() {
    let nd=ngayDatTB;
    nd.setHours(0, 0, 0, 0);
    let t = new Date();
    t.setHours(0, 0, 0, 0);
    if (nd.getTime() === t.getTime()) {
        let now = new Date();
        now.setHours(now.getHours() + 2);
        let [hStr, mStr] = lamTron15Phut(now.getHours(), now.getMinutes());
        gioBatDauInput.min = hStr + ':' + mStr;
        if (gioBatDauInput.value && gioBatDauInput.value < gioBatDauInput.min) {
            gioBatDauInput.value = gioBatDauInput.min;
        }
    } else {
        gioBatDauInput.min = "";
    }
    tinhTienPhong(gioBatDauInput.value, gioKetThucInput.value, thuDatInput.value);
    luuSession();
}


function tinhGioKetThuc() {
    let thoiLuong = parseInt(thoiLuongInput.value);
    let maxThoiLuong = parseInt(thoiLuongInput.max);
    if (!gioBatDauInput.value || isNaN(thoiLuong)) return;
    let [h, m] = gioBatDauInput.value.split(':').map(Number);
    let tongPhut = h * 60 + m + thoiLuong * 60;
    if (tongPhut > 1440) {
        tongPhut = 1440;
        thoiLuong = Math.floor((1440 - (h * 60 + m)) / 60);
        thoiLuongInput.value = thoiLuong;
        thoiLuongInput.max = thoiLuong;
    }
    let gioKT = Math.floor(tongPhut / 60);
    let phutKT = tongPhut % 60;
    if (gioKT === 24) {
        gioKT=23;
        phutKT=59
    }
    gioKetThucInput.value = String(gioKT).padStart(2, '0') + ':' + String(phutKT).padStart(2, '0');
    tinhTienPhong(gioBatDauInput.value, gioKetThucInput.value, thuDatInput.value);
    console.log(gioKetThucInput.value)
    thoiLuongHienTT.textContent = thoiLuong + ' giờ';
    khungGioHienTT.textContent = gioBatDauInput.value + ' - ' + gioKetThucInput.value;
    hienThiDanhSachPhong();
    luuSession();
}

function timPhong() {
    if(parseInt(thoiLuongInput.value)===0) {
        alert('Vui lòng kiểm tra thời lượng!');
        return
    };
    fetch('/dpt/tim-phong', {
        method: 'POST',
        body: JSON.stringify({
            'ngay_dat': ngayDatInput.value,
            'ma_loai_phong_c': loaiPhongInput.value,
            'gio_bat_dau': gioBatDauInput.value,
            'thoi_luong': thoiLuongInput.value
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
console.log("testchon")
    maPhongInput.value = maPhong;
    phongDaChonHienTT.textContent = tenPhong;
    let allPhong = document.querySelectorAll('.phong-box');
    allPhong.forEach(item =>  {
        item.classList.remove('active');
    });
    el.classList.add('active');
    luuSession();
}

function xacNhanDatPhong() {
   document.getElementById('datPhongForm').addEventListener('submit', e=> {
        if (!maPhongInput.value) {
            alert('Vui lòng chọn phòng!');
            e.preventDefault();
        }
        else{
            if (confirm('Có chắc chắn đặt phòng?')) {
                document.getElementById('datPhongForm').submit();
            }
        }
    },{ once: true });
//    if(confirm("Co chac chan dat phong?")===true){
//        fetch('/dpt/xac-nhan', {
//            method: 'post',
//            body: JSON.stringify({
//                'ma_phong': maPhongInput.value
//            }),
//            headers: {
//                'Content-Type': 'application/json'
//            }
//        })
//        .then(res => res.json())
//        .then(result => {
//            if (result.status === 'False') {
//                location.reload();
//                alert(result.status);
//                }
//        })
//    }
}

//function xacNhanVaSubmit(form, message) {
//        form.addEventListener('submit', function(e) {
//            e.preventDefault();
//            if (confirm(message)) {
//                form.submit();
//            }
//        });
//}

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

function khoiTaoDatPhongTruoc() {
    khoiTaoLich();
    updateToiDaNguoi();
    capNhatGioBatDauMin();
    testGBD();
    hienThiDanhSachPhong();
}

document.addEventListener('DOMContentLoaded', function() {
    loaiPhongInput = document.getElementById('loai-phong-input');
    soNguoiInput = document.getElementById('so-nguoi-input');
    gioBatDauInput = document.getElementById('gio-bat-dau-input');
    thoiLuongInput = document.getElementById('thoi-luong-input');
    gioKetThucInput = document.getElementById('gio-ket-thuc-input');
    ngayDatInput = document.getElementById('ngay-dat-input');
    thuDatInput = document.getElementById('thu-dat-input');
    tamTinhInput = document.getElementById('tam-tinh-input');
    maPhongInput =document.getElementById('ma-phong-input');
    loaiHienTT = document.getElementById('loai-tt');
    soLuongHienTT = document.getElementById('so-luong');
    khungGioHienTT = document.getElementById('khung-gio');
    thoiLuongHienTT = document.getElementById('thoi-luong');
    ngayDatHienTT = document.getElementById('ngay-dat');
    phongDaChonHienTT = document.getElementById('phong-da-chon');
    tamTinhHienTT = document.getElementById('tam-tinh');
    phongGrid = document.getElementById('phong-grid');
    lichHienTT = document.getElementById('lich');
    lichGrid = document.querySelector('.lich-grid')
    cacPhanTu = {};
    giaPhongData = [];
    tenCacThang = [
        "Tháng 1", "Tháng 2", "Tháng 3", "Tháng 4", "Tháng 5", "Tháng 6",
        "Tháng 7", "Tháng 8", "Tháng 9", "Tháng 10", "Tháng 11", "Tháng 12"
    ];
    ngayHienTai = null;
    thangHienTai = null;
    namHienTai = null;
    ngayDaChon = null;
    thangDaChon = null;
    namDaChon = null;
    ngayDatTB =null;
    khoiTaoDatPhongTruoc();
    const messInput = document.getElementById('mess');
    if (messInput.value != "") {
        alert(messInput.value);
    }
});