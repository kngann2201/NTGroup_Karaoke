from datetime import datetime, date, time
from sqlalchemy import Column, String, Integer, Time, Boolean, Text, ForeignKey, DateTime, Date, Enum, text,func
from enum import Enum as CustomEnum
from sqlalchemy.orm import relationship, backref

from karaoke import db, app
from flask_login import UserMixin

class GioiTinh(CustomEnum):
    MALE = ("nam", "Nam")
    FEMALE = ("nu", "Nữ")

    def __init__(self, value, label):
        self._value_ = value
        self.label = label

class VaiTroNguoiDung(CustomEnum):
    OWNER = ("chu_quan", "Chủ quán")
    EMPLOYEE = ("nhan_vien", "Nhân viên")
    CUSTOMER = ("khach_hang", "Khách hàng")

    def __init__(self, value, label):
        self._value_ = value
        self.label = label

class LoaiThanhToan(CustomEnum):
    REFUND= ("hoan_tra", "Hoàn trả")
    DEPOSIT = ("dat_coc", "Đặt cọc")
    TOTAL = ("tong_hoa_don", "Tồng hóa đơn")

    def __init__(self, value, label):
        self._value_ = value
        self.label = label

class LoaiDichVu(CustomEnum):
    FOOD = ("do_an", "Đồ ăn")
    DRINK = ("do_uong", "Đồ uống")
    OTHER = ("khac", "Khác")

    def __init__(self, value, label):
        self._value_ = value
        self.label = label

class TinhTrangDatPhong(CustomEnum):
    UNUSED = ("chua_sd", "Chưa sử dụng")
    USED = ("da_sd", "Đã sử dụng")
    CANCELLED = ("bi_huy", "Bị huỷ")

    def __init__(self, value, label):
        self._value_ = value
        self.label = label

class LoaiPhong(db.Model):
    ma_loai_phong = Column(Integer, primary_key=True, autoincrement=True)
    ten_loai_phong = Column(String(45), nullable=False)
    suc_chua = Column(Integer, nullable=False, default=10)
    mo_ta = Column(Text, nullable=True)
    anh_loai_phong =  Column(String(200), nullable=True, default="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766076512/mau-thiet-ke-phong-karaoke-moi-nhat-2022-10-P8051-1659435917184_krtjyr.jpg")
    phongs = relationship("Phong", backref="loai_phong", lazy=True)

    def __str__(self):
        return self.ten_loai_phong

class GiaPhong(db.Model):
    ma_gia_phong = Column(Integer, primary_key=True, autoincrement=True)
    gio_bat_dau = Column(Time, nullable=False)
    gio_ket_thuc = Column(Time, nullable=False)
    gia_phong = Column(Integer, nullable=False, default=0)
    ma_loai_phong = Column(Integer, ForeignKey(LoaiPhong.ma_loai_phong), nullable=False)

class Phong(db.Model):
    ma_phong = Column(Integer, primary_key=True, autoincrement=True)
    ten_phong = Column(String(45), nullable=False)
    dang_bao_tri = Column(Boolean, default=False)
    ma_loai_phong = Column(Integer, ForeignKey(LoaiPhong.ma_loai_phong), nullable=False)
    phieu_dats = relationship("PhieuDatPhong", backref="phong", lazy=True)

    def __str__(self):
        return self.ten_phong

    def to_dict(self):
        return {
            "ma_phong": self.ma_phong,
            "ten_phong": self.ten_phong,
            "ma_loai_phong": self.ma_loai_phong
        }

    @property
    def so_luong_phieu_dat(self):
        return len(self.phieu_dats)

class NguoiDung(UserMixin, db.Model):
    ma_nguoi_dung = Column(Integer, primary_key=True, autoincrement=True)
    dang_tam_khoa = Column(Boolean, default=False)
    ten_nguoi_dung = Column(String(100), nullable=False)
    ten_tk = Column(String(10), nullable=False)
    mat_khau = Column(String(50), nullable=False)
    hinh_dai_dien = Column(String(500), default="https://hinhnenpowerpoint.app/wp-content/uploads/2025/08/avatar-mac-dinh-23.jpg")
    vai_tro = Column(Enum(VaiTroNguoiDung, name="vai_tro_enum"), default=VaiTroNguoiDung.CUSTOMER)
    gioi_tinh = Column(Enum(GioiTinh), default=GioiTinh.MALE)
    sdt = Column(String(10), nullable=False)
    ngay_sinh = Column(Date, nullable=True, default=date(2001, 1, 1))

    khach_hang = relationship("KhachHang", uselist=False, back_populates="nguoi_dung", cascade="all")
    nhan_vien = relationship("NhanVien", uselist=False, back_populates="nguoi_dung", cascade="all")

    def get_id(self):
        return str(self.ma_nguoi_dung)

class KhachHang(db.Model):
    ma_khach_hang = Column(Integer, ForeignKey(NguoiDung.ma_nguoi_dung), nullable=False, primary_key=True)
    so_lan_den = Column(Integer, default=0)
    nguoi_dung = relationship("NguoiDung", back_populates="khach_hang", lazy=True)
    phieu_dps = relationship("PhieuDatPhong", backref="khach_hang")

class NhanVien(db.Model):
    ma_nhan_vien = Column(Integer, ForeignKey(NguoiDung.ma_nguoi_dung), nullable=False, primary_key=True)
    vi_tri = Column(String(45), default="Nhân viên")
    tien_luong = Column(Integer, default=0)
    nguoi_dung = relationship("NguoiDung", back_populates="nhan_vien", lazy=True)
    hoa_dons = relationship("TongHoaDon", backref="nhan_vien", lazy=True)

class PhieuDatPhong(db.Model):
    ma_phieu_dp = Column(Integer, primary_key=True, autoincrement=True)
    gio_bat_dau = Column(DateTime, nullable=False)
    gio_ket_thuc = Column(DateTime, nullable=True)
    thoi_luong_hat = Column(Integer, nullable=False, default=1)
    tinh_trang_dp = Column(Enum(TinhTrangDatPhong), default=TinhTrangDatPhong.UNUSED)
    so_luong = Column(Integer, default=1)
    tien_tam_tinh = Column(Integer, default=0)
    dat_truoc = Column(Boolean, nullable=False, default=False)
    ma_phong = Column(Integer, ForeignKey(Phong.ma_phong), nullable=False)
    ma_khach_hang = Column(Integer, ForeignKey(KhachHang.ma_khach_hang), nullable=False)
    ngay_tao = Column(DateTime, default=datetime.now())

class TongHoaDon(db.Model):
    ma_hoa_don = Column(Integer, primary_key=True, autoincrement=True)
    tong_tien = Column(Integer, nullable=False, default=0)
    da_thanh_toan = Column(Boolean, nullable=False, default=False)
    la_ck = Column(Boolean, nullable=False, default=False)
    tien_khach_dua = Column(Integer, nullable=False, default=0)
    gio_khach_ve = Column(DateTime, nullable=True)
    ma_nhan_vien = Column(Integer, ForeignKey(NhanVien.ma_nhan_vien), nullable=False)
    ma_phieu_dp = Column(Integer, ForeignKey(PhieuDatPhong.ma_phieu_dp), nullable=False, unique=True)

class DichVu(db.Model):
    ma_dich_vu = Column(Integer, primary_key=True, autoincrement=True)
    ten_dich_vu = Column(String(45), nullable=False)
    loai_dv = Column(Enum(LoaiDichVu), nullable=False)
    gia_niem_yet = Column(Integer, nullable=False)
    ton_kho = Column(Integer, nullable=False)
    don_vi_tinh = Column(String(45), nullable=False)
    anh_dich_vu = Column(String(200), nullable=True)


class ChiTietDichVu(db.Model):
    ma_chi_tiet = Column(Integer, primary_key=True, autoincrement=True)
    ma_dich_vu = Column(Integer, ForeignKey(DichVu.ma_dich_vu), nullable=False)
    so_luong = Column(Integer, nullable=False, default=0)
    thoi_gian_goi = Column(DateTime, nullable=False, default=datetime.now())
    tien_dich_vu = Column(Integer, nullable=True, default=0)
    ma_hoa_don = Column(Integer, ForeignKey(TongHoaDon.ma_hoa_don), nullable=False)

class PhieuThanhToan(db.Model):
    ma_thanh_toan = Column(Integer, primary_key=True,autoincrement=True)
    ma_giao_dich=Column(String(100),nullable=False)
    ma_zalopay = Column(String(100), nullable=False)
    loai_tt=Column(Enum(LoaiThanhToan, name="loai_thanh_toan_enum"), default=LoaiThanhToan.DEPOSIT)
    ma_phieu_dp= Column(Integer, ForeignKey(PhieuDatPhong.ma_phieu_dp), nullable=False)
    ngay_tao = Column(DateTime, default=datetime.now())
    tinh_trang=Column(Boolean, default=0)

if __name__ == '__main__':
    with app.app_context():
        # db.create_all()
        # with db.engine.connect() as conn:
        #     conn.execute(
        #         text("DROP TABLE phieu_thanh_toan")
        #     )
        # with db.engine.connect() as conn:
        #     conn.execute(
        #         text("ALTER TABLE phieu_thanh_toan ADD COLUMN tinh_trang BOOLEAN DEFAULT 0")
        #     )
        # l1 = LoaiPhong(ten_loai_phong="Phòng Luxury", suc_chua=10, anh_loai_phong="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766076512/mau-thiet-ke-phong-karaoke-moi-nhat-2022-10-P8051-1659435917184_krtjyr.jpg")
        # l2 = LoaiPhong(ten_loai_phong="Phòng VIP", suc_chua=12, anh_loai_phong="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766076486/phong-vip-05-karaoke-Luxury_migcm1.jpg")
        # l3 = LoaiPhong(ten_loai_phong="Phòng gia đình", suc_chua=10)
        # l4 = LoaiPhong(ten_loai_phong="Phòng tiệc", suc_chua=15)
        # l5 = LoaiPhong(ten_loai_phong="Phòng mini", suc_chua=4)
        # db.session.add_all([l1, l2, l3, l4, l5])
        #
        # dv1 = DichVu(ten_dich_vu="Khô mực tẩm vị", loai_dv=LoaiDichVu.FOOD, gia_niem_yet=200000 ,ton_kho=10,don_vi_tinh="Hộp 100g", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1765101126/kho_muc_bje1lm.jpg")
        # dv2 = DichVu(ten_dich_vu="Khô bò miếng cay", loai_dv=LoaiDichVu.FOOD, gia_niem_yet=180000 ,ton_kho=200,don_vi_tinh="Hộp 150g", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1765034713/kho_bo_vrfsjb.png")
        # dv3 = DichVu(ten_dich_vu="Nước khoáng Evian", loai_dv=LoaiDichVu.DRINK, gia_niem_yet=50000 ,ton_kho=50,don_vi_tinh="Chai 500ml", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1765034712/nuoc_khoang_aroxim.jpg")
        # dv4 = DichVu(ten_dich_vu="Chocolate Ferrero Rocher", loai_dv=LoaiDichVu.FOOD, gia_niem_yet=220000 ,ton_kho=5,don_vi_tinh="Hộp 12 viên", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766065971/OIP_2_wbhsvb.webp")
        # dv5 = DichVu(ten_dich_vu="Bánh mochi lạnh", loai_dv=LoaiDichVu.FOOD, gia_niem_yet=180000 ,ton_kho=7,don_vi_tinh="Hộp 6 cái", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766067067/20-1200x676-2_gprc1t.jpg")
        # dv6 = DichVu(ten_dich_vu="Rượu Walker Black", loai_dv=LoaiDichVu.DRINK, gia_niem_yet=500000 ,ton_kho=10,don_vi_tinh="Chai 700ml", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766065971/OIP_6_x3zstt.webp")
        # dv7 = DichVu(ten_dich_vu="Oshi snack tôm cay", loai_dv=LoaiDichVu.FOOD, gia_niem_yet=10000 ,ton_kho=50,don_vi_tinh="Gói 16g", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766066177/download_1_klb3ob.jpg")
        # dv8 = DichVu(ten_dich_vu="Poca bò lúc lắc", loai_dv=LoaiDichVu.FOOD, gia_niem_yet=15000 ,ton_kho=50,don_vi_tinh="Gói 30g", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766066178/download_awzbpp.jpg")
        # dv9 = DichVu(ten_dich_vu="Cài tóc nơ", loai_dv=LoaiDichVu.OTHER, gia_niem_yet=0 ,ton_kho=10,don_vi_tinh="1 cái", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766067326/pngtree-cute-pink-polka-dot-headband-with-bow-isolated-on-transparent-background-png-image_15854602_cduryw.png")
        # dv10 = DichVu(ten_dich_vu="Cài tóc thỏ", loai_dv=LoaiDichVu.OTHER, gia_niem_yet=0 ,ton_kho=10,don_vi_tinh="1 cái", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766067325/anh-chup-truc-tiep-tu-tren-xuong-cua-hinh-trai-tim-mau-do-tren-nen-trang_1048944-9272992_dbo6xh.avif")
        # dv11 = DichVu(ten_dich_vu="Tóc giả chú hề vui vẻ", loai_dv=LoaiDichVu.OTHER, gia_niem_yet=0 ,ton_kho=5,don_vi_tinh="1 cái", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766066416/c46e31ba653fca07ffe049d7322aa199_p5rhjx.jpg")
        # dv12 = DichVu(ten_dich_vu="Bia Sài Gòn", loai_dv=LoaiDichVu.DRINK, gia_niem_yet=25000 ,ton_kho=50,don_vi_tinh="1 lon", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766066766/thung-24-lon-bia-sai-gon-lager-330ml-202110111038144356_eu5b3d.jpg")
        # dv13 = DichVu(ten_dich_vu="Bia Camel Larger", loai_dv=LoaiDichVu.DRINK, gia_niem_yet=30000 ,ton_kho=50,don_vi_tinh="1 lon", anh_dich_vu="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1766066766/lon-bia-camel-lager-330ml-sleek_ylvssa.jpg")
        # db.session.add_all([dv1, dv2, dv3, dv4, dv5, dv6, dv7, dv8, dv9, dv10, dv11, dv12, dv13])
        #
        # import hashlib
        # matkhau = hashlib.md5("123".encode('utf-8')).hexdigest()
        # u = NguoiDung(ten_nguoi_dung="Chủ quán", ten_tk="0365999902".strip(), mat_khau=matkhau, hinh_dai_dien="https://res.cloudinary.com/dkzxdp1gi/image/upload/v1765094208/avatar-cute-3_vbnxpz.jpg", sdt="0365999902", vai_tro = VaiTroNguoiDung.OWNER)
        # db.session.add(u)
        #
        # db.session.commit()
        #
        # g6 = GiaPhong(gio_bat_dau='06:00:00', gio_ket_thuc='18:00:00', gia_phong=360000, ma_loai_phong=1)
        # g7 = GiaPhong(gio_bat_dau='06:00:00', gio_ket_thuc='18:00:00', gia_phong=240000, ma_loai_phong=2)
        # g8 = GiaPhong(gio_bat_dau='06:00:00', gio_ket_thuc='18:00:00', gia_phong=170000, ma_loai_phong=3)
        # g9 = GiaPhong(gio_bat_dau='06:00:00', gio_ket_thuc='18:00:00', gia_phong=500000, ma_loai_phong=4)
        # g10 = GiaPhong(gio_bat_dau='06:00:00', gio_ket_thuc='18:00:00', gia_phong=120000, ma_loai_phong=5)
        # g11 = GiaPhong(gio_bat_dau='06:00:00', gio_ket_thuc='24:00:00', gia_phong=400000, ma_loai_phong=1)
        # g12 = GiaPhong(gio_bat_dau='18:00:00', gio_ket_thuc='24:00:00', gia_phong=300000, ma_loai_phong=2)
        # g13 = GiaPhong(gio_bat_dau='18:00:00', gio_ket_thuc='24:00:00', gia_phong=150000, ma_loai_phong=3)
        # g14 = GiaPhong(gio_bat_dau='18:00:00', gio_ket_thuc='24:00:00', gia_phong=450000, ma_loai_phong=4)
        # g15 = GiaPhong(gio_bat_dau='18:00:00', gio_ket_thuc='24:00:00', gia_phong=100000, ma_loai_phong=5)
        # g1 = GiaPhong(gio_bat_dau='00:00:00', gio_ket_thuc='06:00:00', gia_phong=440000, ma_loai_phong=1)
        # g2 = GiaPhong(gio_bat_dau='00:00:00', gio_ket_thuc='06:00:00', gia_phong=360000, ma_loai_phong=2)
        # g3 = GiaPhong(gio_bat_dau='00:00:00', gio_ket_thuc='06:00:00', gia_phong=120000, ma_loai_phong=3)
        # g4 = GiaPhong(gio_bat_dau='00:00:00', gio_ket_thuc='06:00:00', gia_phong=400000, ma_loai_phong=4)
        # g5 = GiaPhong(gio_bat_dau='00:00:00', gio_ket_thuc='06:00:00', gia_phong=80000, ma_loai_phong=5)
        # db.session.add_all([g1, g2, g3, g4, g5, g6, g7, g8, g9, g10, g11, g12, g13, g14, g15])
        #
        # p1 = Phong(ten_phong='A302', ma_loai_phong=1)
        # p2 = Phong(ten_phong='A301', ma_loai_phong=1)
        # p3 = Phong(ten_phong='A204', ma_loai_phong=2)
        # p4 = Phong(ten_phong='A203', ma_loai_phong=2)
        # p5 = Phong(ten_phong='A202', ma_loai_phong=3)
        # p6 = Phong(ten_phong='A201', ma_loai_phong=4)
        # p7 = Phong(ten_phong='A104', ma_loai_phong=4)
        # p8 = Phong(ten_phong='A103', ma_loai_phong=4)
        # p9 = Phong(ten_phong='A102', ma_loai_phong=5)
        # p10 = Phong(ten_phong='A101', ma_loai_phong=5)
        # db.session.add_all([p1, p2, p3, p4, p5, p6, p7, p8, p9, p10])
        #
        # db.session.commit()

        # from datetime import datetime
        # phieu_dp = PhieuDatPhong(
        #     gio_bat_dau=datetime.now(),
        #     thoi_luong_hat=120,
        #     tinh_trang_dp=TinhTrangDatPhong.UNUSED,
        #     ma_phong=1,
        #     ma_khach_hang=1
        # )
        # db.session.add(phieu_dp)
        # db.session.commit()

        print("Tạo dữ liệu thành công!")
