import datetime

import cloudinary
from flask_wtf.file import FileField
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user, logout_user
from flask_admin import Admin, AdminIndexView, expose, BaseView
from flask_admin.theme import Bootstrap4Theme
from wtforms import IntegerField, StringField
import hashlib

from karaoke.dao import lay_phieu_dat
from karaoke.models import VaiTroNguoiDung, DichVu, LoaiPhong, NguoiDung, NhanVien, KhachHang, Phong, TongHoaDon
from karaoke import app, db, dao
from flask import redirect, request, jsonify


@app.route('/doanh-thu/ngay')
def doanh_thu_ngay():
    ngay = request.args.get('ngay')
    lp = request.args.get('loai_phong')
    ket_qua = dao.doanh_thu_theo_ngay(ngay, lp)
    if ket_qua:
        return jsonify(ket_qua)
    else :
        return jsonify([])

@app.route('/doanh-thu/thang')
def doanh_thu_thang():
    thang = request.args.get('thang')
    lp = request.args.get('loai_phong')
    ket_qua = dao.doanh_thu_theo_thang(thang, lp)
    if ket_qua:
        return jsonify(ket_qua)
    else :
        return jsonify([])

@app.route('/doanh-thu/tuy-chinh')
def doanh_thu_tc():
    bd = request.args.get('from')
    kt = request.args.get('to')
    lp = request.args.get('loai_phong')
    ket_qua = dao.doanh_thu_tuy_chinh(bd, kt, lp)
    if ket_qua:
        return jsonify(ket_qua)
    else :
        return jsonify([])

@app.route('/xu-huong-su-dung/ngay')
def xu_huong_ngay():
    ngay = request.args.get('ngay')
    lp = request.args.get('loai_phong')
    ket_qua = dao.xu_huong_su_dung_ngay(ngay, lp)
    if ket_qua:
        data = [{"ten_phong": p.ten_phong, "so_phieu": p.so_phieu} for p in ket_qua]
        return jsonify(data)
    else:
        return jsonify([])

@app.route('/xu-huong-su-dung/thang')
def xu_huong_thang():
    thang_nam = request.args.get('thang')
    lp = request.args.get('loai_phong')
    ket_qua = dao.xu_huong_su_dung_thang(thang_nam, lp)
    if ket_qua:
        data = [{"ten_phong": p.ten_phong, "so_phieu": p.so_phieu} for p in ket_qua]
        return jsonify(data)
    else:
        return jsonify([])

@app.route('/xu-huong-su-dung/tuy-chinh')
def xu_huong_tc():
    bd = request.args.get('from')
    kt = request.args.get('to')
    lp = request.args.get('loai_phong')
    ket_qua = dao.xu_huong_su_dung_tuy_chinh(bd, kt, lp)
    if ket_qua:
        data = [{"ten_phong": p.ten_phong, "so_phieu": p.so_phieu} for p in ket_qua]
        return jsonify(data)
    else :
        return jsonify([])

class AuthenticatedView(ModelView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and \
            current_user.vai_tro == VaiTroNguoiDung.OWNER

class MyServiceView(AuthenticatedView):
    column_list = ["ten_dich_vu", "loai_dv.label", "gia_niem_yet", "ton_kho"]
    column_searchable_list = ["ten_dich_vu"]
    column_filters = ["loai_dv"]
    column_sortable_list = ["ton_kho", "gia_niem_yet"]
    column_labels = {
        "ten_dich_vu": "Tên dịch vụ",
        "loai_dv.label": "Loại dịch vụ",
        "gia_niem_yet": "Giá niêm yết",
        "ton_kho": "Tồn kho"
    }

    form_excluded_columns = ["anh_dich_vu"]

    form_extra_fields = {
        "anh-dich_vu_upload": FileField("Ảnh dịch vụ")
    }
    def on_model_change(self, form, model, is_created):
        file = form.anh_dich_vu_upload.data
        if file:
            res = cloudinary.uploader.upload(file)
            file_path = res['secure_url']
            model.anh_dich_vu = file_path

class MyRoomView(AuthenticatedView):
    column_list = ["ten_phong", "loai_phong.ten_loai_phong", "loai_phong.suc_chua", "mo_ta"]
    column_searchable_list = ["ten_phong"]
    column_filters = ["loai_phong.ten_loai_phong"]
    column_labels = {
        "ten_phong": "Tên phòng",
        "loai_phong.ten_loai_phong": "Loại phòng",
        "loai_phong.suc_chua": "Sức chứa",
        "mo_ta" : "Xu hướng sử dụng"
    }

    def _mo_ta(view, context, model, name):
        so_phieu = len(model.phieu_dats)
        if so_phieu >= 5:
            return "Hot Pick"
        elif so_phieu >= 2:
            return "Phòng được ưa chuộng"
        else:
            return ""

    column_formatters = {
        "mo_ta": _mo_ta
    }

    form_excluded_columns = ["phieu_dats"]

class MyCustomerView(AuthenticatedView):
    column_list = ["ma_nguoi_dung","ten_nguoi_dung", "khach_hang.so_lan_den", "sdt", "ngay_sinh", "gioi_tinh.label", "khach_than_thiet"]
    column_searchable_list = ["ten_nguoi_dung"]
    column_sortable_list = ["khach_hang.so_lan_den"]
    column_labels = {
        "ma_nguoi_dung": "Mã khách hàng",
        "ten_nguoi_dung": "Tên khách hàng",
        "khach_hang.so_lan_den": "Số lần đến hát",
        "sdt": "Số điện thoại",
        "ngay_sinh": "Ngày sinh",
        "gioi_tinh.label": "Giới tính",
        "khach_than_thiet": "Khách thân thiết"
    }
    form_excluded_columns = ["khach_hang", "nhan_vien", "vai_tro", "hinh_dai_dien"]

    form_extra_fields = {
        "so_lan_den": IntegerField("Số lần đến", default=0),
        "hinh_dai_dien_upload": FileField("Hình đại diện")
    }

    def _khach_than_thiet(view, context, model, name):
        if model.khach_hang.so_lan_den >= 10:
            return "Khách thân thiết"
        return "Khách thường"

    column_formatters = {
        "khach_than_thiet": _khach_than_thiet
    }

    def get_query(self):
        return super().get_query().filter(
            self.model.vai_tro == "CUSTOMER"
        )

    def get_count_query(self):
        return super().get_count_query().filter(NguoiDung.vai_tro == VaiTroNguoiDung.CUSTOMER)

    def on_model_change(self, form, model, is_created):
        if form.mat_khau.data:
            model.mat_khau = hashlib.md5(form.mat_khau.data.encode('utf-8')).hexdigest()
        if not model.khach_hang:
            model.khach_hang = KhachHang(ma_khach_hang=model.ma_nguoi_dung)
        model.khach_hang.so_lan_den = form.so_lan_den.data
        file = form.hinh_dai_dien_upload.data
        if file:
            res = cloudinary.uploader.upload(file)
            file_path = res['secure_url']
            model.hinh_dai_dien = file_path

class MyEmployeeView(AuthenticatedView):
    column_list = ["ma_nguoi_dung","ten_nguoi_dung", "nhan_vien.vi_tri", "nhan_vien.tien_luong", "sdt", "ngay_sinh", "gioi_tinh.label"]
    column_searchable_list = ["ten_nguoi_dung"]
    column_filters = ["nhan_vien.vi_tri"]
    column_sortable_list = ["nhan_vien.tien_luong"]
    column_labels = {
        "ma_nguoi_dung": "Mã nhân viên",
        "ten_nguoi_dung": "Tên nhân viên",
        "nhan_vien.vi_tri": "Vị trí làm việc",
        "nhan_vien.tien_luong": "Tiền lương tháng",
        "sdt": "Số điện thoại",
        "ngay_sinh": "Ngày sinh",
        "gioi_tinh.label": "Giới tính"
    }
    form_excluded_columns = ["khach_hang", "nhan_vien", "vai_tro"]

    form_extra_fields = {
        "vi_tri": StringField("Vị trí"),
        "tien_luong": IntegerField("Tiền lương", default=10000000),
        "hinh_dai_dien_upload": FileField("Hình đại diện")
    }

    def get_query(self):
        return super().get_query().filter(
            self.model.vai_tro == "EMPLOYEE"
        )

    def get_count_query(self):
        return super().get_count_query().filter(NguoiDung.vai_tro == VaiTroNguoiDung.EMPLOYEE)

    def on_model_change(self, form, model, is_created):
        model.vai_tro = VaiTroNguoiDung.EMPLOYEE
        if form.mat_khau.data:
            model.mat_khau = hashlib.md5(form.mat_khau.data.encode('utf-8')).hexdigest()
        if not model.nhan_vien:
            model.nhan_vien = NhanVien(ma_nhan_vien=model.ma_nguoi_dung)
        model.nhan_vien.vi_tri = form.vi_tri.data
        model.nhan_vien.tien_luong = form.tien_luong.data
        file = form.hinh_dai_dien_upload.data
        if file:
            res = cloudinary.uploader.upload(file)
            file_path = res['secure_url']
            model.hinh_dai_dien = file_path

class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self) -> str:
        err_msg = request.args.get("err_msg")
        return self.render('admin/index.html', err_msg=err_msg, cq=VaiTroNguoiDung.OWNER)

class MyAdminLogoutView(BaseView):
    @expose('/')
    def index(self) -> str:
        logout_user()
        return redirect('/admin')

    def is_accessible(self) -> bool:
        return current_user.is_authenticated

class MyStatView(BaseView):
    def is_accessible(self) -> bool:
        return current_user.is_authenticated and current_user.vai_tro == VaiTroNguoiDung.OWNER
    @expose('/')
    def create_view(self):
        err_msg = None
        today = datetime.datetime.now()
        return self.render('admin/chart.html', err_msg=err_msg, today=today, lp=dao.lay_ds_loai_phong())

admin = Admin(app=app, name="NTGROUP KARAOKE", theme=Bootstrap4Theme(), index_view=MyAdminIndexView(name="Trang Chủ"))
admin.add_view(MyServiceView(DichVu, db.session, name="Quản lý dịch vụ", endpoint="ql-dich-vu", category="Quản lý thông tin"))
admin.add_view(MyRoomView(Phong, db.session, name="Quản lý phòng", endpoint="ql-phong", category="Quản lý thông tin"))
admin.add_view(MyCustomerView(NguoiDung, db.session, name="Quản lý khách hàng", endpoint="ql-khach-hang", category="Quản lý thông tin"))
admin.add_view(MyEmployeeView(NguoiDung, db.session, name="Quản lý nhân viên", endpoint="ql-nhan-vien", category="Quản lý thông tin"))

admin.add_view(MyStatView("Báo cáo doanh thu"))

admin.add_view(MyAdminLogoutView("Đăng xuất"))

