from datetime import datetime, timedelta
import cloudinary.uploader
from flask import Blueprint, render_template, request, redirect, jsonify, session, url_for, Flask, config, send_file, \
    flash, make_response
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO
pdfmetrics.registerFont(TTFont('ArialUnicode', 'Arial.ttf'))
from karaoke import app, login, db, dao, admin
from karaoke.models import LoaiDichVu, ChiTietDichVu, GioiTinh, LoaiPhong, VaiTroNguoiDung, TinhTrangDatPhong, GiaPhong
from flask_login import current_user, login_user

employee_bp= Blueprint("employee", __name__)

UPLOAD_FOLDER = '/path/to/the/uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}


@employee_bp.route('/nhan-vien')
def index_nv():
    if current_user.is_authenticated and current_user.vai_tro != VaiTroNguoiDung.EMPLOYEE:
        return redirect('/dang-xuat')
    if current_user.is_authenticated:
        ds_loai_phong = dao.lay_ds_loai_phong()
        mess = ""
        if session.get('mess'):
            mess = session.get('mess')
        return render_template('employee/datphong.html', loai_phong=ds_loai_phong, mess=mess)
    else:
        return redirect('/dang-nhap?role=EMPLOYEE')

@employee_bp.route('/dtq/tim-so', methods=['post'])
def tim_so():
    data = request.get_json()
    num = data.get('num')
    mess=None
    try:
        khach = dao.xet_nguoi_dung_bang_so_dien_thoai(num)
        if khach:
            if khach.vai_tro == VaiTroNguoiDung.EMPLOYEE:
                mess = "Số điện thoại này là của nhân viên"
            else:
                if session.get('khach'):
                    del session['khach']
                session['khach'] = {
                    "ma_nguoi_dung": khach.ma_nguoi_dung,
                    "ten_nguoi_dung": khach.ten_nguoi_dung,
                    "sdt": khach.sdt
                }
                return jsonify({
                    "status": True,
                    "ton_tai":True,
                    "khach": {
                        "id": khach.ma_nguoi_dung,
                        "ten": khach.ten_nguoi_dung,
                        "sdt": khach.sdt
                    }
                })
        else :
            return jsonify({"status": False,"ton_tai":False})
    except:
        mess = "Hệ thống đang bị lỗi! Vui lòng quay lại sau!"
    return jsonify({"status": False,"mess": mess})


@employee_bp.route('/dtq/xac-nhan', methods=['post'])
def dtq_xac_nhan():
    ma_phong = request.json.get('ma_phong')
    so_luong = request.json.get('so_luong')
    thoi_luong = request.json.get('thoi_luong')
    ten_khach = request.json.get('ten_khach')
    sdt = request.json.get('sdt')
    kiem_tra=request.json.get('tt_tkt')
    tien_tam_tinh = request.json.get('tien_tam_tinh')
    gio_bat_dau=request.json.get('gio_bat_dau')
    mess=None
    # print(khach["ma_nguoi_dung"])
    try:
        gio_bat_dau_dt = datetime.strptime(gio_bat_dau, "%H:%M").time()
        ngay_dat_dt = datetime.now().date()
        gio_bat_dau_cu_the = datetime.combine(ngay_dat_dt, gio_bat_dau_dt)
        phieu_trung = dao.kiem_tra_truoc_thanh_toan(ma_phong, gio_bat_dau_cu_the, int(thoi_luong))
        # print("ma_nguoi_dung %d", current_user.ma_nguoi_dung)
        if phieu_trung is None:
            if kiem_tra == 1:
                print(1)
                khach = session.get('khach')
                dao.tao_phieu_dtq(ma_phong, int(thoi_luong), gio_bat_dau_cu_the,so_luong,tien_tam_tinh,int(khach["ma_nguoi_dung"]), current_user.ma_nguoi_dung)
            else:
                dao.tao_phieu_dtq_ktk(ma_phong, int(thoi_luong), gio_bat_dau_cu_the,so_luong,tien_tam_tinh,ten_khach,sdt, current_user.ma_nguoi_dung)

            mess = "Dat thanh cong"
            del session['khach']
            return jsonify({"status": True,"mess": mess})
        else:
            mess = "Da co nguoi dat"
    except Exception as e:
        mess = str(e)
        print(mess)
    return jsonify({"mess": mess})

@employee_bp.route('/dtq/tim-phong', methods=['POST'])
def dpt_tim_phong():
    loai_phong = request.json.get('ma_loai_phong_c')
    thoi_luong = request.json.get('thoi_luong')
    gio_bat_dau = request.json.get('gio_bat_dau')
    print(gio_bat_dau)
    gio_bat_dau_dt = datetime.strptime(gio_bat_dau, "%H:%M").time()
    ngay_dat_dt = datetime.now().date()
    gio_bat_dau_cu_the = datetime.combine(ngay_dat_dt, gio_bat_dau_dt)
    phong_trong = dao.lay_phong_trong(
        ma_loai_phong=int(loai_phong),
        gio_bat_dau=gio_bat_dau_cu_the,
        thoi_luong=int(thoi_luong)
    )
    print(phong_trong)
    return jsonify({
        "success": True,
        "phong_trong": phong_trong
    })


# @employee_bp.route('/dtq/huy', methods=['delete'])
# def huy_dat_tai_quay():
#     if 'dat_tai_quay' in session:
#         del session['dat_tai_quay']
#     return jsonify({"message": "True"})


@employee_bp.route('/nhan-vien/tra-cuu-dp')
def nv_tra_cuu_dp():
    ngay_c = request.args.get('ngay')
    tinh_trang = request.args.get('tinh_trang')
    sdt = request.args.get('sdt')
    ds_phieu = dao.tra_cuu_dp(ngay_c,tinh_trang, sdt)
    for p in ds_phieu:
        hoadon = dao.lay_hoa_don_theo_mpdp(p.ma_phieu_dp)
        if hoadon is None:
            p.da_thanh_toan = False
        else:
            p.da_thanh_toan = hoadon.da_thanh_toan
        t = dao.lay_tt_phong(p.ma_phong)
        p.ten_phong = t.ten_phong
    return render_template('employee/tracuudp.html', ds_phieu=ds_phieu,
                           tt=list(TinhTrangDatPhong), ngay_c=ngay_c, tinh_trang=tinh_trang,
                           tt_dp=TinhTrangDatPhong, sdt=sdt)

@employee_bp.route('/nhan-vien/huy-phieu/<ma_phieu>', methods=['PUT'])
def nv_huy_phieu(ma_phieu):
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    if phieu:
        phieu.tinh_trang_dp = TinhTrangDatPhong.CANCELLED
        db.session.commit()
        return jsonify({"message": "success"})
    else:
        jsonify({"message": "404"})

@employee_bp.route('/nhan-vien/cap-nhat-khach-den/<ma_phieu>', methods=['POST'])
def nv_cap_nhat(ma_phieu):
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    if phieu:
        if phieu.gio_bat_dau > datetime.now():
            return jsonify({"status": "False", "mess": "Chưa tới thời gian đặt"})
        phieu.tinh_trang_dp = TinhTrangDatPhong.USED
        dao.tao_hoa_don(ma_dp=ma_phieu, ma_nv=current_user.ma_nguoi_dung,tien=phieu.tien_tam_tinh)
        db.session.commit()
        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "404", "mess":"Lỗi hệ thống"})

@app.route('/nhan-vien/thanh-toan-tong')
def nv_thanh_toan_tong():
    ma_phieu = request.args.get("ma_phieu", type=int)
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    hoa_don = dao.lay_hoa_don_theo_mpdp(ma_phieu)
    phieu.tien_thua_phong=0
    phieu.gio_ve=datetime.now()
    tien_dich_vu = 0
    phieu.tien_tra_khach=0
    if phieu:
        phieu.ten_khach = phieu.khach_hang.nguoi_dung.ten_nguoi_dung
        phieu.ma_khach_hang=phieu.khach_hang.ma_khach_hang
        phieu.so_lan_den=phieu.khach_hang.so_lan_den
        phong = dao.lay_tt_phong(phieu.phong.ma_phong)
        if hoa_don:
            ds = dao.lay_chi_tiet_dv(hoa_don.ma_hoa_don)
            for dv in ds:
                tien_dich_vu += dv.tien_dich_vu
        if phieu.gio_ket_thuc > datetime.now():
            # gio_bat_dau = phieu.gio_bat_dau.strftime("%H:%M")
            # gio_ket_thuc = datetime.now().strftime("%H:%M")
            thu_dat = datetime.now()
            gia_phong_data = dao.lay_gia_phong_theo_ma_phong(ma_phong=int(phieu.ma_phong))
            gioBD = phieu.gio_bat_dau.hour + phieu.gio_bat_dau.minute / 60
            gioKT = thu_dat.hour + thu_dat.minute / 60
            khung = [
                {"start": 0, "end": 6},
                {"start": 6, "end": 18},
                {"start": 18, "end": 24}
            ]
            tong_tien = 0
            for k in khung:
                start = max(k["start"], gioBD)
                end = min(k["end"], gioKT)
                if end > start:
                    khung_end = 0 if k["end"] == 24 else k["end"]
                    khung_info = next(
                        (
                            d for d in gia_phong_data
                            if int(d["gio_bat_dau"].split(":")[0]) == k["start"]
                               and int(d["gio_ket_thuc"].split(":")[0]) == khung_end
                        ),
                        None
                    )
                    if khung_info:
                        gia = int(khung_info["gia_phong"])
                        if thu_dat.weekday() in (5, 6):
                            gia = round(gia * 1.2)
                        tong_tien += gia * (end - start)
            tong_tien=round(tong_tien)
            if phieu.dat_truoc == False:
                phieu.tien_tam_tinh=tong_tien
            else:
                phieu.tien_thua_phong = int(phieu.tien_tam_tinh - tong_tien *1.1)
        if phieu.dat_truoc == True:
            phieu.tien_tong = round(tien_dich_vu * 1.1)
            if phieu.tien_tong > phieu.tien_thua_phong:
                phieu.tien_tong=phieu.tien_tong-phieu.tien_thua_phong
            else :
                phieu.tien_tra_khach=round(phieu.tien_thua_phong - phieu.tien_tong)
            phieu.tien_tam_tinh=round(phieu.tien_tam_tinh/1.1)
        else :
            phieu.tien_tong=int((phieu.tien_tam_tinh + tien_dich_vu)*1.1)
            dao.cap_nhat_phieu_dat_phong(phieu.ma_phieu_dp, phieu.tien_tam_tinh, datetime.now())
        if phieu.khach_hang.so_lan_den >= 9:
            phieu.tien_tong = round(phieu.tien_tong * 0.95)
        phieu.tien_can = phieu.tien_tong
    return render_template('employee/thanhtoanhd.html', phieu=phieu, hoa_don=hoa_don
                            , phong=phong, tien_dich_vu=tien_dich_vu)

@employee_bp.route('/nhan-vien/xac-nhan-ttt/<ma_phieu>', methods=['put'])
def nv_xac_nhan_ttt(ma_phieu):
    la_ck=request.json.get("la_ck")
    tien_khach_dua=request.json.get("tien_khach_dua")
    ma_khach_hang=request.json.get("ma_khach_hang")
    tien_tong=request.json.get("tien_tong")
    cn = dao.cap_nhat_tong_hoa_don(ma_phieu,int(tien_khach_dua),tien_tong,la_ck,ma_khach_hang)
    if cn:
        return jsonify({"message": "success"})
    else:
        return jsonify({"message": "false"})

@employee_bp.route('/nhan-vien/tai-khoan', methods=['post', 'get'])
def nv_tai_khoan():
    nv = dao.lay_nv(current_user.ma_nguoi_dung)
    err_msg = None
    if request.method.__eq__("POST"):
        mk = request.form.get("mat_khau")
        cf = request.form.get("xac_nhan_mk")

        if mk and mk != cf:
            err_msg = "Mật khẩu không khớp!"
        else:
            hoten = request.form.get('ten_nguoi_dung')
            file = request.files.get('anh_dai_dien')
            gioitinh = request.form.get('gioi_tinh')
            sdt = request.form.get('sdt')
            ngaysinh = request.form.get('ngay_sinh')

            file_path = None
            if file:
                res = cloudinary.uploader.upload(file)
                file_path = res['secure_url']

            try:
                dao.sua_thong_tin_nguoi_dung(
                    current_user.ma_nguoi_dung,
                    hoten=hoten,
                    mk=mk if mk else None,
                    sdt=sdt,
                    gioitinh=gioitinh,
                    ngaysinh=ngaysinh if ngaysinh else None,
                    anh=file_path
                )
                print("Đổi thông tin tài khoản thành công!")
            except Exception as e:
                db.session.rollback()
                print(e)
                err_msg = "Hệ thống đang bị lỗi! Vui lòng quay lại sau!"

    return render_template('employee/taikhoan.html', nv = nv, gt = list(GioiTinh), err_msg=err_msg)


def fmt_tien_vnd(tien):
    return f"{int(tien):,}"

@app.route('/generate_invoice/<ma_phieu>', methods=['GET'])
def generate_invoice(ma_phieu):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=(15*inch, 11*inch))

    story = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        name='tiltle',
        fontName='ArialUnicode',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=20,
        textColor=colors.darkblue
    )
    date_style = ParagraphStyle(
        name='st',
        fontName='ArialUnicode',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=10,
        textColor=colors.black
    )
    today = datetime.today().date()
    story.append(Paragraph("Tổng hoá đơn", title_style))
    story.append(Paragraph(f"Ngày xuất hoá đơn : {today}", date_style))
    story.append(Spacer(1, 20))

    data = [
        ['Phòng đặt', 'Thời lượng hát (phút)', 'Tiền phòng', 'Tiền dịch vụ', 'VAT (10%)', 'Tổng thanh toán']
    ]
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    hoa_don = dao.lay_hoa_don_theo_mpdp(ma_phieu)
    tien_dich_vu = 0
    if phieu:
        phieu.ten_khach = phieu.khach_hang.nguoi_dung.ten_nguoi_dung
        phieu.ma_khach_hang = phieu.khach_hang.ma_khach_hang
        phieu.so_lan_den = phieu.khach_hang.so_lan_den
        phong = dao.lay_tt_phong(phieu.phong.ma_phong)
        if hoa_don:
            ds = dao.lay_chi_tiet_dv(hoa_don.ma_hoa_don)
            for dv in ds:
                tien_dich_vu += dv.tien_dich_vu
        if phieu.dat_truoc == True:
            phieu.tien_tam_tinh = int(phieu.tien_tam_tinh/1.1)
        phieu.tien_tong = (phieu.tien_tam_tinh + tien_dich_vu + (tien_dich_vu + phieu.tien_tam_tinh) * 0.1)
        tien_vat = (tien_dich_vu + phieu.tien_tam_tinh) * 0.1
        if phieu.khach_hang.so_lan_den >= 10:
            story.append(Paragraph("Khách thân thiết (giảm giá 5%)", date_style))
            phieu.tien_tong = phieu.tien_tong * 0.95
        phieu.tien_can = phieu.tien_tong
        data.append([phong.ten_phong,
                     int((phieu.gio_ket_thuc - phieu.gio_bat_dau).total_seconds() / 60),
                     fmt_tien_vnd(phieu.tien_tam_tinh),
                     fmt_tien_vnd(tien_dich_vu),
                     fmt_tien_vnd(int(tien_vat)),
                     fmt_tien_vnd(int(phieu.tien_tong))])
        story.append(Paragraph(f"Khách hàng : {phieu.khach_hang.nguoi_dung.ten_nguoi_dung}", date_style))

    table = Table(data, colWidths=[1.5*inch, 2*inch, 2*inch, 2.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        # Helvetica - Bold
        ('FONTNAME', (0, 0), (-1, 0), 'ArialUnicode'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        # ()
    ]))
    story.append(table)
    story.append(Spacer(1, 30))

    # Build the PDF
    doc.build(story)

    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename="hoa_don.pdf"'
    return response
