const ctx = document.getElementById('chart-doanh-thu').getContext('2d');
const btnNgay = document.getElementById('btn-ngay-dt');
const btnThang = document.getElementById('btn-thang-dt');
const btnTC = document.getElementById('btn-thoi-gian-dt');
const chonTG = document.getElementById('chon-tg-container');
const input = document.getElementById('chon-tg')
const formTuyChinh = document.getElementById('form-tuy-chinh');
const fromDate = document.getElementById('from-date');
const toDate = document.getElementById('to-date');

const ctxXH = document.getElementById('chart-xu-huong').getContext('2d');
const btnNgayXH = document.getElementById('btn-ngay-xh');
const btnThangXH = document.getElementById('btn-thang-xh');
const btnTCXH = document.getElementById('btn-thoi-gian-xh');
const chonTGXH = document.getElementById('chon-tg-container-xh');
const inputXH = document.getElementById('chon-tg-xh')
const formTuyChinhXH = document.getElementById('form-tuy-chinh-xh');
const fromDateXH = document.getElementById('from-date-xh');
const toDateXH = document.getElementById('to-date-xh');

let kieuLocDT = 'ngay'
let kieuLocXH = 'ngay'
let myChart = null;
let xuHuongChart = null;
const now = new Date();



function taoChartDoanhThu(labels, datas) {
    if (myChart) {
        myChart.destroy();
    }
    myChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Doanh thu các phòng',
                data: datas,
                borderWidth: 1
            }]
        },
        options: {
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

function setActive(btn) {
    btnNgay.classList.remove('active');
    btnThang.classList.remove('active');
    btnTC.classList.remove('active');
    btn.classList.add('active');
}

function setActiveXH(btn) {
    btnNgayXH.classList.remove('active');
    btnThangXH.classList.remove('active');
    btnTCXH.classList.remove('active');
    btn.classList.add('active');
}

function hienChonNgay(chon, form) {
    chon.style.display = 'flex';
    form.style.display = 'none';
}

function hienFormTuyChinh(chon, form) {
    chon.style.display = 'none';
    form.style.display = 'flex';
}

btnNgay.addEventListener('click', function() {
    kieuLocDT = 'ngay';
    input.type = 'date';
    input.value = now.toISOString().split('T')[0];
    setActive(btnNgay);
    hienChonNgay(chonTG, formTuyChinh);
});

btnThang.addEventListener('click', function() {
    kieuLocDT = 'thang';
    input.type = 'month';
    const month = String(now.getMonth() + 1).padStart(2, '0');
    input.value = `${now.getFullYear()}-${month}`;
    setActive(btnThang);
    hienChonNgay(chonTG, formTuyChinh);
});

btnTC.addEventListener('click', () => {
    setActive(btnTC);
    hienFormTuyChinh(chonTG, formTuyChinh);
});

btnNgayXH.addEventListener('click', function() {
    kieuLocXH = 'ngay';
    inputXH.type = 'date';
    inputXH.value = now.toISOString().split('T')[0];
    setActiveXH(btnNgayXH);
    hienChonNgay(chonTGXH, formTuyChinhXH);
});

btnThangXH.addEventListener('click', function() {
    kieuLocXH = 'thang';
    inputXH.type = 'month';
    const month = String(now.getMonth() + 1).padStart(2, '0');
    inputXH.value = `${now.getFullYear()}-${month}`;
    setActiveXH(btnThangXH);
    hienChonNgay(chonTGXH, formTuyChinhXH)
});

btnTCXH.addEventListener('click', () => {
    setActiveXH(btnTCXH);
    hienFormTuyChinh(chonTGXH, formTuyChinhXH);
});

function locDT() {
    let tg = document.getElementById('chon-tg').value;
    let loaiPhong = document.getElementById('select-loai-phong-dt').value;
    if(!tg) return alert("Vui lòng chọn thời gian!");
    fetch(`/doanh-thu/${kieuLocDT}?${kieuLocDT}=${tg}&loai_phong=${loaiPhong}`)
    .then(res => res.json())
    .then(data => {
        let labels = data.map(d => d.phong);
        let datas = data.map(d => d.doanh_thu);
        taoChartDoanhThu(labels, datas);
    });
}

function taoChartXuHuong(labels, datas) {
    if (xuHuongChart) {
        xuHuongChart.destroy();
    }
    xuHuongChart = new Chart(ctxXH, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Số lần đặt phòng',
                data: datas,
                backgroundColor: 'rgba(54, 162, 235, 0.6)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}

function locXH() {
    let loaiPhongXH = document.getElementById('select-loai-phong-xh').value;
    let tg = document.getElementById('chon-tg-xh').value;
    if(!tg) return alert("Vui lòng chọn thời gian!");
    fetch(`/xu-huong-su-dung/${kieuLocXH}?${kieuLocXH}=${tg}&loai_phong=${loaiPhongXH}`)
    .then(res => res.json())
    .then(data => {
        let labels = data.map(d => d.ten_phong);
        let datas = data.map(d => d.so_phieu);
        taoChartXuHuong(labels, datas);
    });
}

function locTC (event) {
    event.preventDefault();
    let from = fromDate.value;
    let to = toDate.value;
    let loaiPhong = document.getElementById('select-loai-phong-dt').value;
    if(!from || !to)
        return alert("Vui lòng chọn thời gian!");
    fetch(`/doanh-thu/tuy-chinh?from=${from}&to=${to}&loai_phong=${loaiPhong}`)
        .then(res => res.json())
        .then(data => {
            let labels = data.map(d => d.phong);
            let datas = data.map(d => d.doanh_thu);
            taoChartDoanhThu(labels, datas);
        });
}

function locXHTC (event) {
    event.preventDefault();
    let from = fromDateXH.value;
    let to = toDateXH.value;
    let loaiPhongXH = document.getElementById('select-loai-phong-xh').value;
    if(!from || !to)
        return alert("Vui lòng chọn thời gian!");
    fetch(`/xu-huong-su-dung/tuy-chinh?from=${from}&to=${to}&loai_phong=${loaiPhongXH}`)
        .then(res => res.json())
        .then(data => {
            let labels = data.map(d => d.ten_phong);
            let datas = data.map(d => d.so_phieu);
            taoChartXuHuong(labels, datas);
        });
}

window.onload = function () {
    locDT();
    locXH();
}