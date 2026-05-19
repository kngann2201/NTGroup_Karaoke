from datetime import datetime, timedelta
import cloudinary.uploader
from flask import Blueprint, render_template, request, redirect, jsonify, session, url_for, Flask, config
from karaoke import app, login, db, dao, admin
from karaoke.models import LoaiDichVu, ChiTietDichVu, GioiTinh, LoaiPhong, VaiTroNguoiDung, TinhTrangDatPhong, GiaPhong
from flask_login import current_user, login_user, logout_user
from decorators import anonymous_required
from karaoke.routes.customer import customer_bp
from karaoke.routes.employee import employee_bp

from routes.pay import pay_bp, order_status


@app.route('/')
def index():
    if current_user.is_authenticated and current_user.vai_tro != VaiTroNguoiDung.CUSTOMER:
        return redirect('/dang-xuat')
    loai_phong = LoaiPhong.query.all()
    la_cuoi_tuan = datetime.today().weekday() >= 5
    for l in loai_phong:
        l.gia = dao.lay_gia_loai_phong(l.ma_loai_phong)
        if la_cuoi_tuan:
            for g in l.gia:
                g.gia_phong *= 1.2

    return render_template('customer/trangchu.html', loai_phong=loai_phong)

@app.route('/admin-login', methods=['post'])
def admin_login_process():
    username = request.form.get("username")
    password = request.form.get("password")

    user = dao.xac_thuc_nguoi_dung(username, password, VaiTroNguoiDung.OWNER)

    if user:
        login_user(user)
        return redirect("/admin")
    else:
        return redirect(url_for('admin.index', err_msg="Sai tài khoản hoặc mật khẩu!"))

@app.route('/dang-nhap', methods=['get', 'post'])
@anonymous_required
def dang_nhap():
    err_msg = None
    role = request.args.get('role')
    if request.method.__eq__('POST'):
        username = request.form.get('username')
        password = request.form.get('password')
        user = dao.xac_thuc_nguoi_dung(username, password, role)
        if user:
            login_user(user)
            if user.vai_tro == VaiTroNguoiDung.EMPLOYEE:
                return redirect('/nhan-vien')
            else:
                return redirect('/')
        else:
            err_msg = "Tài khoản hoặc mật khẩu không đúng!"

    return render_template('dangnhap.html', err_msg=err_msg, ds_vai_tro=list(VaiTroNguoiDung))

@login.user_loader
def lay_nguoi_dung(ma_nguoi_dung):
    return dao.lay_nguoi_dung_bang_ma(ma_nguoi_dung)

@app.route('/dang-ki', methods=['get', 'post'])
def dang_ki():
    err_msg = None
    if request.method.__eq__("POST"):
        password = request.form.get('password')
        confirm = request.form.get('confirm')
        if password.__eq__(confirm):
            username = request.form.get('username')
            if dao.co_ton_tai(username) == False:
                name = request.form.get('name')
                file = request.files.get('avatar')
                gender = request.form.get('gender')
                birthday = request.form.get('birthday')
                if birthday=="":
                    birthday = datetime.today().strftime('%Y-%m-%d')
                file_path = None
                if file:
                    res = cloudinary.uploader.upload(file)
                    file_path = res['secure_url']
                try:
                    dao.them_khach(name, username, password, file_path, gender, birthday)
                    return redirect('/dang-nhap?role=CUSTOMER')
                except Exception as e:
                    print(e)
                    db.session.rollback()
                    err_msg = "Hệ thống đang bị lỗi! Vui lòng quay lại sau!"
            else:
                err_msg = "Số điện thoại này đã được đăng kí!"
        else:
            err_msg = "Mật khẩu không khớp!"

    return render_template('customer/dangki.html', gioitinh=list(GioiTinh), err_msg=err_msg)

@app.route('/dang-xuat')
def dang_xuat():
    if not current_user.is_authenticated:
        return redirect('/')

    if current_user.vai_tro == VaiTroNguoiDung.OWNER:
        logout_user()
        return redirect('/admin')
    elif current_user.vai_tro == VaiTroNguoiDung.EMPLOYEE:
        logout_user()
        return redirect('/dang-nhap?role=EMPLOYEE')
    else:
        logout_user()
        return redirect('/')

@app.route('/tai-khoan', methods=['post', 'get'])
def tai_khoan():
    err_msg = None
    vip = dao.khach_vip(current_user.ma_nguoi_dung)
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

    return render_template('customer/taikhoan.html', err_msg=err_msg, gt = list(GioiTinh), vip=vip)

@app.route('/popup-tt/<int:app_trans_id>', methods=['get'])
def popup_tt(app_trans_id):
    order_status(app_trans_id)

if __name__ == '__main__':
    app.register_blueprint(pay_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(customer_bp)
    app.run(debug=True, port=5002)
