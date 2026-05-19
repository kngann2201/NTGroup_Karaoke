from datetime import datetime, timedelta
import cloudinary.uploader
import requests
from flask import Blueprint, render_template, request, redirect, jsonify, session, url_for, Flask, config
from karaoke import app, login, db, dao, admin
from karaoke.models import LoaiDichVu, ChiTietDichVu, GioiTinh, LoaiPhong, VaiTroNguoiDung, TinhTrangDatPhong, GiaPhong
from flask_login import current_user, login_user, logout_user
from decorators import anonymous_required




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



@app.route('/dat-phong-truoc', methods=['GET'])
def dat_phong_truoc():
    ds_loai_phong = dao.lay_ds_loai_phong()
    saved_data = session.get('dat_phong_data')
    info_book = session.get('phieu_thanh_toan')
    if info_book:
        return redirect(url_for('pay.check'))
    mess=""
    if session.get('mess'):
        mess=session.get('mess')

    if not saved_data:
        session['dat_phong_data'] = {
            'ngay_dat_c': datetime.now().strftime('%d/%m/%Y'),
            'ma_loai_phong_c': "",
            'gio_bat_dau': "",
            'thoi_luong': 1,
            'so_nguoi': 1,
            'tam_tinh': 0,
            'gio_ket_thuc': ""
        }
    return render_template(
        'customer/dptruoc.html',
        loai_phong=ds_loai_phong,
        mess=mess
    )

@app.route('/dpt/luu-session', methods=['post'])
def dpt_luu_session():
    session['dat_phong_data'] = {
        'ngay_dat_c': request.json.get('ngay_dat_c'),
        'ma_loai_phong_c': request.json.get('ma_loai_phong'),
        'gio_bat_dau': request.json.get('gio_bat_dau'),
        'thoi_luong': request.json.get('thoi_luong'),
        'so_nguoi': request.json.get('so_nguoi'),
        'tam_tinh': int(request.json.get('tam_tinh') or 0),
        'gio_ket_thuc': request.json.get('gio_ket_thuc')
    }
    return jsonify({"success": True})

@app.route('/dpt/tim-phong', methods=['POST'])
def dpt_tim_phong():
    ngay_dat = request.json.get('ngay_dat')
    loai_phong = request.json.get('ma_loai_phong_c')
    gio_bat_dau = request.json.get('gio_bat_dau')
    thoi_luong = request.json.get('thoi_luong')

    if not all([ngay_dat, loai_phong, gio_bat_dau, thoi_luong]):
        return jsonify({"success": False, "message": "Thiếu thông tin"})

    gio_bat_dau_dt = datetime.strptime(gio_bat_dau, "%H:%M").time()
    ngay_dat_dt = datetime.strptime(ngay_dat, "%d/%m/%Y").date()
    gio_bat_dau_cu_the = datetime.combine(ngay_dat_dt, gio_bat_dau_dt)
    phong_trong = dao.lay_phong_trong(
        ma_loai_phong=int(loai_phong),
        gio_bat_dau=gio_bat_dau_cu_the,
        thoi_luong=int(thoi_luong)
    )
    return jsonify({
        "success": True,
        "phong_trong": phong_trong
    })

@app.route('/dpt/gia-phong/all', methods=['POST'])
def dpt_gia_phong_all():
    ma_loai_phong = request.json.get('ma_loai_phong')
    lay_gia_phong = dao.lay_gia_phong_all(ma_loai_phong=int(ma_loai_phong))

    if not lay_gia_phong:
        return jsonify({"message": "False"})

    return jsonify(lay_gia_phong)

@app.route('/dpt/xac-nhan', methods=['post'])
def dpt_xac_nhan():
    ma_phong = request.form.get('ma-phong')
    saved_data = session.get('dat_phong_data')
    if ma_phong or saved_data:
        try:
            gio_bat_dau_dt = datetime.strptime(saved_data['gio_bat_dau'], "%H:%M").time()
            ngay_dat_dt = datetime.strptime(saved_data['ngay_dat_c'], "%d/%m/%Y").date()
            gio_bat_dau_cu_the = datetime.combine(ngay_dat_dt, gio_bat_dau_dt)
            phieu_trung = dao.kiem_tra_truoc_thanh_toan(ma_phong,gio_bat_dau_cu_the,saved_data['thoi_luong'])
            if phieu_trung is None:
                thanh_toan_data = session.get('phieu_thanh_toan')
                if thanh_toan_data:
                    session['phieu_thanh_toan']={}
                session['phieu_thanh_toan'] = {
                    'data_dat': saved_data,
                    'ma_phong': ma_phong,
                }
                return render_template('customer/thanhtoan.html')
            info_book = session.get('phieu_thanh_toan')
            if info_book:
                return redirect(url_for('pay.check'))
            mess="Da co nguoi dat"
        except Exception as e:
                mess=str(e)
    return render_template('customer/dptruoc.html',loai_phong=dao.lay_ds_loai_phong(),mess=mess)

@app.route('/dpt/huy', methods=['delete'])
def delete_phieu():
    if 'dat_phong_data' in session:
        del session['dat_phong_data']
    return jsonify({"message": "True"})



@app.route('/goi-dich-vu')
def goi_dv():
    phong_dang_sd = dao.lay_ds_phong_dang_sd(current_user.ma_nguoi_dung)
    if not phong_dang_sd:
        return render_template('customer/popup.html',
                               msg="Không thể gọi dịch vụ vì không có phòng đang được sử dụng!")
    q = request.args.get("q")
    loai_dv_c = request.args.get("loai_dv", default="")
    dich_vu = dao.lay_ds_dich_vu(q=q, loai_dv=loai_dv_c)
    phong_c = request.args.get("usedroom", type=int, default=phong_dang_sd[0].ma_phong)
    ma_hd = 8
    if phong_c:
        ma_hd = dao.lay_hoa_don(phong_c).ma_hoa_don
    return render_template('customer/goidv.html', loai_dv=list(LoaiDichVu), dich_vu=dich_vu, q=q,
           loai_dv_c=loai_dv_c, phong_dang_sd=phong_dang_sd, phong_c=phong_c, ma_hd=ma_hd)

@app.route('/api/goi-dv', methods=['post', 'get'])
def add_to_cart():
    cart = session.get('cart')
    if not cart:
        cart = {}

    ma_dv = str(request.json.get('ma_dich_vu'))
    dv = dao.lay_dv(ma_dv)
    if ma_dv in cart:
        cart[ma_dv]["so_luong"] += 1
    else:
        cart[ma_dv] = {
            "ma_dich_vu": ma_dv,
            "gia_niem_yet": dv.gia_niem_yet,
            "anh_dich_vu": dv.anh_dich_vu,
            "ton_kho": dv.ton_kho,
            "ten_dich_vu": dv.ten_dich_vu,
            "so_luong": 1
        }
    session['cart'] = cart
    return jsonify({"success": True, "count": len(cart),"cart":list(cart.values())})

@app.route('/api/goi-dv/<ma_dich_vu>', methods=['delete'])
def delete_cart(ma_dich_vu):
    cart = session.get('cart')
    if cart and ma_dich_vu in cart:
        del session['cart'][ma_dich_vu]
        session['cart'] = cart
        session.modified = True
    return jsonify({"message": "success"})

@app.route('/api/xoa-het-dv', methods=['delete'])
def delete_all_cart():
    del session['cart']
    return jsonify({"message": "success"})

@app.route("/api/phieu-ct-dv", methods=["post"])
def luu_chi_tiet_dv():
    data = request.get_json()
    phong = data.get("phong")
    cart = session.get('cart', {})
    items = cart.values()
    if items:
        hd = dao.lay_hoa_don(phong)

        for item in items:
            dao.them_chi_tiet_dv(
                ma_dich_vu=item['ma_dich_vu'],
                so_luong=item['so_luong'],
                tien_dich_vu=item['so_luong']*item['gia_niem_yet'],
                ma_hoa_don=hd.ma_hoa_don)
            dv = dao.lay_dv(item['ma_dich_vu'])
            if dv:
                if dv.ton_kho < item['so_luong']:
                    return jsonify({
                        "message": f"Dịch vụ {dv.ten_dich_vu} không đủ tồn kho!"
                    })
                dv.ton_kho -= item['so_luong']
        try:
            db.session.commit()
            del session['cart']
            return jsonify({"message": "success"})
        except:
            db.session.rollback()
            msg = "Hệ thống đang bận, vui lòng thử lại sau!"
            return render_template('customer/popup.html', msg=msg)



@app.route('/ls-dat-phong')
def ls_dp():
    ds_phieu = dao.lay_phieu_dat(current_user.ma_nguoi_dung)
    thanh_toan={}
    mes_tt= ""
    for p in ds_phieu:
        t = dao.lay_tt_phong(p.ma_phong)
        p.ten_phong = t.ten_phong
        thanh_toan = dao.kiem_tra_phieu_hoan(p.ma_phieu_dp)
        if thanh_toan != None:
            mes_tt="- Đang hoàn"
        else:
            mes_tt=""
        p.mes_tt = mes_tt


    return render_template("customer/lsdatphong.html", ds_phieu=ds_phieu, tt=TinhTrangDatPhong)

@app.route("/chi-tiet-hd")
def lay_chi_tiet_hd():
    ma_phieu = request.args.get("ma_phieu", type=int)
    print(ma_phieu)
    if not ma_phieu:
        return render_template('customer/popup.html', msg="Hệ thống đang có lỗi!")
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    tien_dich_vu = 0
    ds_dich_vu_sd = []
    phong = None
    gia_phong = None
    hoa_don = None
    if phieu:
        hoa_don = dao.lay_hoa_don_theo_phieu_dat(ma_phieu)
        phieu.ten_khach = phieu.khach_hang.nguoi_dung.ten_nguoi_dung
        print(hoa_don.ma_hoa_don)
        phong = dao.lay_tt_phong(phieu.phong.ma_phong)
        gia_phong = dao.lay_gia_loai_phong(phong.ma_loai_phong)
        if hoa_don:
            hoa_don.pttt = dao.is_ck(hoa_don.ma_hoa_don)
            ds = dao.lay_chi_tiet_dv(hoa_don.ma_hoa_don)
            dv_group = {}
            for dv in ds:
                if dv.ma_dich_vu not in dv_group:
                    tt_dv = dao.lay_dv(dv.ma_dich_vu)
                    dv.ten_dv = tt_dv.ten_dich_vu
                    dv.don_gia = tt_dv.gia_niem_yet
                    dv_group[dv.ma_dich_vu] = dv
                else:
                    dv_group[dv.ma_dich_vu].so_luong += dv.so_luong
                    dv_group[dv.ma_dich_vu].tien_dich_vu += dv.tien_dich_vu
                tien_dich_vu += dv.tien_dich_vu
            ds_dich_vu_sd = list(dv_group.values())

    return render_template('customer/cthoadon.html', phieu=phieu, hoa_don=hoa_don,
                           ds_dich_vu_sd=ds_dich_vu_sd, phong=phong, gia_phong=gia_phong, tien_dich_vu=tien_dich_vu)

@app.route('/huy-phieu')
def huy_phieu():
    ds = dao.lay_phieu_dat(current_user.ma_nguoi_dung)
    now = datetime.now()
    gio_huy = now + timedelta(hours=1)
    ds_phieu = [p for p in ds if (p.tinh_trang_dp == TinhTrangDatPhong.UNUSED and p.gio_bat_dau >= gio_huy)]
    for p in ds_phieu:
        t = dao.lay_tt_phong(p.ma_phong)
        p.ten_phong = t.ten_phong
    return render_template("customer/huyphong.html", ds_phieu=ds_phieu)

@app.route('/huy-phong/<ma_phieu_dp>', methods=['PUT'])
def huy_dat_phong(ma_phieu_dp):
    h = dao.huy_phieu(ma_phieu_dp)
    if h:
        return jsonify({"message": "success"})

    return render_template('customer/popup.html', msg="Hệ thống đang bận, vui lòng thử lại sau!")




@app.route('/nhan-vien')
def index_nv():
    if current_user.is_authenticated and current_user.vai_tro != VaiTroNguoiDung.EMPLOYEE:
        return redirect('/dang-xuat')
    if current_user.is_authenticated:
        ds_loai_phong = dao.lay_ds_loai_phong()
        saved_data = session.get('dat_phong_data')
        info_book = session.get('phieu_thanh_toan')
        if info_book:
            return redirect(url_for('pay.check'))
        mess = ""
        if session.get('mess'):
            mess = session.get('mess')

        if not saved_data:
            session['dat_phong_data'] = {
                'ngay_dat_c': datetime.now().strftime('%d/%m/%Y'),
                'ma_loai_phong_c': "",
                'gio_bat_dau': "",
                'thoi_luong': 1,
                'so_nguoi': 1,
                'tam_tinh': 0,
                'gio_ket_thuc': ""
            }
        return render_template(
            'employee/datphong.html',
            loai_phong=ds_loai_phong,
            mess=mess
        )
    else:
        return redirect('/dang-nhap?role=EMPLOYEE')

@app.route('/nhan-vien/thanh-toan')
def nv_thanh_toan():
    return render_template('employee/trangchu.html')

@app.route('/nhan-vien/tra-cuu-dp')
def nv_tra_cuu_dp():
    ngay_c = request.args.get('ngay')
    tinh_trang = request.args.get('tinh_trang')
    sdt = request.args.get('sdt')
    ds_phieu = dao.tra_cuu_dp(ngay_c,tinh_trang, sdt)
    for p in ds_phieu:
        t = dao.lay_tt_phong(p.ma_phong)
        p.ten_phong = t.ten_phong
    return render_template('employee/tracuudp.html', ds_phieu=ds_phieu,
                           tt=list(TinhTrangDatPhong), ngay_c=ngay_c, tinh_trang=tinh_trang,
                           tt_dp=TinhTrangDatPhong, sdt=sdt)

@app.route('/nhan-vien/huy-phieu/<ma_phieu>', methods=['PUT'])
def nv_huy_phieu(ma_phieu):
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    if phieu:
        phieu.tinh_trang_dp = TinhTrangDatPhong.CANCELLED
        db.session.commit()
        return jsonify({"message": "success"})
    else:
        jsonify({"message": "404"})

@app.route('/nhan-vien/cap-nhat-khach-den/<ma_phieu>', methods=['POST'])
def nv_cap_nhat(ma_phieu):
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu)
    if phieu:
        phieu.tinh_trang_dp = TinhTrangDatPhong.USED
        dao.tao_hoa_don(ma_dp=ma_phieu, ma_nv=current_user.ma_nguoi_dung)
        db.session.commit()
        return jsonify({"message": "success"})
    else:
        jsonify({"message": "404"})

@app.route('/nhan-vien/tai-khoan', methods=['post', 'get'])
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


# @app.route('/check/<app_trans_id>', methods=['get'])
# def check(app_trans_id):
#     if str(order_status(app_trans_id)) == "1":
#         info_book = session.get('phieu_thanh_toan')
#         print(info_book)
#         print(info_book['data_dat'])
#         dao.them_dat_phong(info_book['data_dat'], info_book['ma_phong'], True,app_trans_id)
#         del session['dat_phong_data']
#         del session['phieu_thanh_toan']
#     return redirect("/dat-phong-truoc")

# @app.route('/popup-tt/<int:app_trans_id>', methods=['get'])
# def popup_tt(app_trans_id):

if __name__ == '__main__':
    app.run(debug=True, port=5002)
