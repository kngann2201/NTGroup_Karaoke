from datetime import datetime, timedelta

from flask_login import current_user
from sqlalchemy import func, and_
from karaoke.models import DichVu, NguoiDung, KhachHang, LoaiPhong, Phong, PhieuDatPhong, VaiTroNguoiDung, \
    TinhTrangDatPhong, TongHoaDon, GiaPhong, NhanVien, ChiTietDichVu, PhieuThanhToan
from karaoke import app, db
import hashlib

def xac_thuc_nguoi_dung(taikhoan, matkhau, vaitro):
    matkhau = hashlib.md5(matkhau.encode('utf-8')).hexdigest()
    return NguoiDung.query.filter(NguoiDung.ten_tk.__eq__(taikhoan), NguoiDung.mat_khau.__eq__(matkhau), NguoiDung.vai_tro.__eq__(vaitro)).first()

def co_ton_tai(username):
     return NguoiDung.query.filter(NguoiDung.ten_tk.__eq__(username)).first() is not None

def them_khach(ten, taikhoan, matkhau, hinhdaidien, gioitinh, ngaysinh):
    matkhau = hashlib.md5(matkhau.encode('utf-8')).hexdigest()
    u = NguoiDung(ten_nguoi_dung=ten,ten_tk=taikhoan.strip(),
                  mat_khau=matkhau.strip(),sdt=taikhoan,
                  hinh_dai_dien=hinhdaidien,
                  gioi_tinh=gioitinh, ngay_sinh=ngaysinh)
    db.session.add(u)
    db.session.flush()
    kh = KhachHang(ma_khach_hang=u.ma_nguoi_dung)
    db.session.add(kh)
    db.session.commit()

def lay_nguoi_dung_bang_ma(ma_nguoi_dung):
    return NguoiDung.query.get(ma_nguoi_dung)

def khach_vip(makh):
    query = KhachHang.query.filter_by(ma_khach_hang=makh).first()
    if query.so_lan_den < 10:
        return False
    else:
        return True

def sua_thong_tin_nguoi_dung(ma, hoten=None, mk=None, sdt=None, gioitinh=None, ngaysinh=None, anh=None):
    user = NguoiDung.query.filter_by(ma_nguoi_dung=ma).first()
    if not user:
        return False

    if hoten:
        user.ten_nguoi_dung = hoten
    if mk:
        user.mat_khau = hashlib.md5(mk.encode('utf-8')).hexdigest()
    if sdt:
        user.sdt = sdt
    if gioitinh:
        user.gioi_tinh = gioitinh
    if ngaysinh:
        user.ngay_sinh = ngaysinh
    if anh:
        user.hinh_dai_dien = anh

    db.session.commit()
    return True


def lay_ds_dich_vu(q=None, loai_dv=None):
    query = DichVu.query.filter(DichVu.ton_kho>0)
    if q:
        query = query.filter(DichVu.ten_dich_vu.contains(q))
    if loai_dv:
        query = query.filter(DichVu.loai_dv.__eq__(loai_dv))
    return query.all()

def lay_dv(ma_dv):
    return DichVu.query.filter(DichVu.ma_dich_vu.__eq__(ma_dv)).first()

def them_chi_tiet_dv(ma_dich_vu, so_luong, tien_dich_vu, ma_hoa_don):
    chitiet = ChiTietDichVu(
        ma_dich_vu=ma_dich_vu,
        so_luong=so_luong,
        tien_dich_vu=tien_dich_vu,
        ma_hoa_don=ma_hoa_don
    )
    hd = TongHoaDon.query.filter_by(ma_hoa_don=ma_hoa_don).first()
    hd.tong_tien += tien_dich_vu*1.1
    db.session.add(hd)
    db.session.add(chitiet)


def lay_chi_tiet_dv(ma_hoa_don):
    return ChiTietDichVu.query.filter_by(ma_hoa_don=ma_hoa_don).all()


def lay_ds_loai_phong():
    return LoaiPhong.query.all()

def lay_gia_loai_phong(ma_loai_phong):
    return GiaPhong.query.filter_by(
        ma_loai_phong=ma_loai_phong
    ).order_by(GiaPhong.gio_bat_dau).all()

def lay_ds_phong_dang_sd(makh):
    ds = (
        db.session.query(
            Phong.ma_phong,
            Phong.ten_phong,
            PhieuDatPhong.ma_phieu_dp,
            TongHoaDon.ma_hoa_don
        )
        .join(PhieuDatPhong, PhieuDatPhong.ma_phong == Phong.ma_phong)
        .join(TongHoaDon, TongHoaDon.ma_phieu_dp == PhieuDatPhong.ma_phieu_dp)
        .filter(
            PhieuDatPhong.ma_khach_hang == makh,
            PhieuDatPhong.tinh_trang_dp == TinhTrangDatPhong.USED,
            TongHoaDon.da_thanh_toan == False
        )
        .all()
    )
    return ds

def lay_tt_phong(ma_phong):
    return Phong.query.filter_by(ma_phong=ma_phong).first()

def lay_ds_phong():
    return Phong.query.all()


def tao_hoa_don(ma_dp, ma_nv,tien):
    hd = TongHoaDon(ma_phieu_dp=ma_dp, ma_nhan_vien=ma_nv,tong_tien=tien)
    db.session.add(hd)
    return hd

def lay_hoa_don(ma_phong, ma_kh):
    phieu = PhieuDatPhong.query.filter_by(ma_phong=ma_phong, tinh_trang_dp=TinhTrangDatPhong.USED, ma_khach_hang=ma_kh).first()
    if phieu:
        return TongHoaDon.query.filter_by(ma_phieu_dp=phieu.ma_phieu_dp).first()
    else :
        return TongHoaDon()

def lay_hoa_don_theo_mpdp(ma):
    return TongHoaDon.query.filter_by(ma_phieu_dp=ma).first()

def lay_hoa_don_all(ma_phong):
    phieu = PhieuDatPhong.query.filter_by(ma_phong=ma_phong, tinh_trang_dp=TinhTrangDatPhong.USED).all()
    tong_tien = 0
    for p in phieu:
        hd = TongHoaDon.query.filter_by(ma_phieu_dp=p.ma_phieu_dp).first()
        tong_tien += hd.tong_tien
        return tong_tien

def lay_hoa_don_theo_phieu_dat(ma_phieu):
    return TongHoaDon.query.filter_by(ma_phieu_dp=ma_phieu).first()

def cap_nhat_tong_hoa_don(ma_phieu,tien_khach_dua,tien_tong,ck,ma_khach_hang):
    query = TongHoaDon.query.filter_by(ma_phieu_dp=ma_phieu).first()
    try :
        if int(ck)==1:
            query.la_ck=True
        query.gio_khach_ve=datetime.now()
        query.tien_khach_dua=tien_khach_dua
        query.tong_tien=tien_tong
        query.da_thanh_toan=True
        query.ma_nhan_vien=current_user.ma_nguoi_dung
        db.session.commit()
        queryK = KhachHang.query.filter_by(ma_khach_hang=ma_khach_hang).first()
        queryK.so_lan_den +=1
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(e)
        return False

def is_ck(ma_hoa_don):
    query = TongHoaDon.query.filter_by(ma_hoa_don=ma_hoa_don).first()
    if query.la_ck==True:
        return "Chuyển khoản"
    else:
        return "Tiền mặt"

def cap_nhat_phieu_dat_phong(ma_phieu,tien_tam_tinh,gio_ket_thuc):
    query = PhieuDatPhong.query.filter_by(ma_phieu_dp=ma_phieu).first()
    # try:
    query.tien_tam_tinh = tien_tam_tinh
    query.gio_ket_thuc = gio_ket_thuc
    i=int((gio_ket_thuc - query.gio_bat_dau).total_seconds() / 3600)
    if i>0:
        query.thoi_luong_hat = i
    else:
        query.thoi_luong_hat = 1
    db.session.commit()
    #     return True
    # except Exception as e:
    #     db.session.rollback()
    #     print(e)
    #     return False

def ds_phieu_dat(ma_phong):
    return PhieuDatPhong.query.filter_by(ma_phong=ma_phong, tinh_trang_dp=TinhTrangDatPhong.USED).all()

def lay_phieu_dat(makh):
    return PhieuDatPhong.query.filter_by(ma_khach_hang=makh).all()

def lay_phieu_dat_bang_ma_phieu(ma_phieu):
    return PhieuDatPhong.query.filter_by(ma_phieu_dp=ma_phieu).first()

def huy_phieu(p):
    if p:
        p.tinh_trang_dp = TinhTrangDatPhong.CANCELLED
        db.session.commit()
        return True
    else:
        return False


def lay_nv(ma):
    return NhanVien.query.filter_by(ma_nhan_vien=ma).first()

def tra_cuu_dp(ngay_chon=None, tinh_trang=None, sdt=None):
    query = PhieuDatPhong.query
    if ngay_chon:
        ngay_chon = datetime.strptime(ngay_chon, '%Y-%m-%d').date()
        query = query.filter(func.date(PhieuDatPhong.gio_bat_dau) == ngay_chon)
    if tinh_trang:
        query = query.filter(PhieuDatPhong.tinh_trang_dp == tinh_trang)
    if sdt:
        query = query.join(PhieuDatPhong.khach_hang).join(KhachHang.nguoi_dung).filter(NguoiDung.sdt == sdt.strip())

    return query.all()

def lay_ds_loai_phong(loai_phong=None):
    return LoaiPhong.query.all()

def lay_gia_phong(ma_loai_phong, gio_bat_dau_db,gio_ket_thuc_db):
    query = db.session.query(GiaPhong).filter(
        GiaPhong.ma_loai_phong == ma_loai_phong,
        GiaPhong.gio_bat_dau <= gio_bat_dau_db,
        GiaPhong.gio_ket_thuc >= gio_ket_thuc_db,
    ).first()
    return query

def lay_gia_phong_all(ma_loai_phong):
    query = GiaPhong.query.filter(GiaPhong.ma_loai_phong == ma_loai_phong )
    result = []
    for g in query:
        result.append({
            "ma_loai_phong": g.ma_loai_phong,
            "gio_bat_dau": g.gio_bat_dau.strftime("%H:%M"),
            "gio_ket_thuc": g.gio_ket_thuc.strftime("%H:%M"),
            "gia_phong": g.gia_phong
        })
    return result

def lay_gia_phong_theo_ma_phong(ma_phong):
    query = Phong.query.filter(Phong.ma_phong==ma_phong).first()
    t= lay_gia_phong_all(query.ma_loai_phong)
    return t

def lay_phong_trong(ma_loai_phong, gio_bat_dau, thoi_luong):
    gio_ket_thuc = gio_bat_dau + timedelta(hours=thoi_luong)

    ds_phong = db.session.query(Phong).filter(
        Phong.ma_loai_phong == ma_loai_phong,
        Phong.dang_bao_tri == False
    ).all()

    ket_qua = []

    for p in ds_phong:
        bi_trung_2=None
        bi_trung = db.session.query(PhieuDatPhong).filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            PhieuDatPhong.gio_bat_dau <= gio_ket_thuc,
            PhieuDatPhong.gio_ket_thuc >= gio_bat_dau,
            PhieuDatPhong.tinh_trang_dp != "CANCELLED"
        ).first()
        if bi_trung is not None:
            if bi_trung.tinh_trang_dp == "USED":
                bi_trung_2= db.session.query(TongHoaDon).filter(
                    TongHoaDon.ma_phieu_dp==bi_trung.ma_phieu_dp,
                    TongHoaDon.da_thanh_toan== False
                ).first()

        ket_qua.append({
            "phong": p.to_dict(),
            "is_busy": bi_trung_2 is not None
        })
    print(ket_qua)
    return ket_qua

def kiem_tra_truoc_thanh_toan(ma_phong,gio_bat_dau,thoi_luong):
    thoi_luong = int(thoi_luong)
    gio_ket_thuc = gio_bat_dau + timedelta(hours=thoi_luong)
    bi_trung = db.session.query(PhieuDatPhong).filter(
        PhieuDatPhong.ma_phong == ma_phong,
        PhieuDatPhong.gio_bat_dau < gio_ket_thuc,
        PhieuDatPhong.gio_ket_thuc > gio_bat_dau
    ).first()
    print(bi_trung)
    return bi_trung

def tao_phieu_dp(saved_data,ma_phong,bien):
    ngay_dat = datetime.strptime(saved_data['ngay_dat_c'], "%d/%m/%Y").date()
    r = PhieuDatPhong(
        ma_khach_hang=current_user.ma_nguoi_dung,
        ma_phong=ma_phong,
        gio_bat_dau=str(datetime.combine(ngay_dat, datetime.strptime(f"{saved_data['gio_bat_dau']}", "%H:%M").time())),
        gio_ket_thuc=str(datetime.combine(ngay_dat, datetime.strptime(f"{saved_data['gio_ket_thuc']}", "%H:%M").time())),
        thoi_luong_hat=saved_data['thoi_luong'],
        so_luong=saved_data['so_nguoi'],
        tien_tam_tinh=saved_data['tam_tinh'],
        dat_truoc=bien,
        ngay_tao=datetime.now()
    )
    db.session.add(r)
    db.session.commit()
    return r

def lay_ma_phieu_dp(ma_khach_hang,ngay_tao):
    l = db.session.query(PhieuDatPhong).filter(
        PhieuDatPhong.ma_khach_hang == ma_khach_hang,
        PhieuDatPhong.ngay_tao == ngay_tao,
    ).first()
    return l

def them_dat_phong(saved_data,ma_phong,bien,ma_giao_dich,ma_zalopay):
    r= tao_phieu_dp(saved_data,ma_phong,bien)
    if bien :
        l=lay_ma_phieu_dp(r.ma_khach_hang,r.ngay_tao)
        tao_thanh_toan_dpt(ma_giao_dich,l.ma_phieu_dp,ma_zalopay)

def tao_thanh_toan_dpt(ma_giao_dich,ma_phieu_dp, ma_zalopay,loai):
    r = PhieuThanhToan(
        ma_giao_dich=ma_giao_dich,
        ma_phieu_dp=ma_phieu_dp,
        ma_zalopay=ma_zalopay,
        loai_tt=loai
    )
    db.session.add(r)
    db.session.commit()

def set_trinh_trang_ptt(ma_giao_dich):
    r= PhieuThanhToan.query.filter_by(ma_giao_dich=ma_giao_dich).first()
    r.tinh_trang = 1
    db.session.add(r)
    db.session.commit()

def kiem_tra_phieu_hoan(ma_phieu_dp):
    query = PhieuThanhToan.query.filter(
        PhieuThanhToan.ma_phieu_dp == ma_phieu_dp,
        PhieuThanhToan.tinh_trang == True,
        PhieuThanhToan.loai_tt == "REFUND"
    ).first()

    return query

def lay_phieu_tt_bang_madpt(ma_phieu):
    return PhieuThanhToan.query.filter_by(ma_phieu_dp=ma_phieu).first()

def xoa_phieu (ma_phieu):
    p = PhieuDatPhong.query.filter_by(ma_phieu_dp=ma_phieu).first()
    if p:
        db.session.delete(p)
        db.session.commit()
        return True
    return False



def tao_phieu_dtq(ma_phong,thoi_luong,gio_bat_dau,so_luong,tien_tam_tinh,ma, ma_nv):
    r = PhieuDatPhong(
        ma_phong=ma_phong,
        gio_bat_dau=gio_bat_dau,
        gio_ket_thuc=datetime.now() + timedelta(hours=thoi_luong),
        thoi_luong_hat=thoi_luong,
        so_luong=so_luong,
        ma_khach_hang=ma,
        tien_tam_tinh=tien_tam_tinh,
        ngay_tao=datetime.now(),
        tinh_trang_dp='USED'
    )
    db.session.add(r)
    db.session.flush()
    db.session.add(tao_hoa_don(r.ma_phieu_dp, ma_nv, tien_tam_tinh))
    db.session.commit()

def tao_phieu_dtq_ktk(ma_phong,thoi_luong,gio_bat_dau,so_luong,tien_tam_tinh, ten_khach, sdt, ma_nv):
    matkhau = hashlib.md5("123".encode('utf-8')).hexdigest()
    u = NguoiDung(
        ten_nguoi_dung=ten_khach,
        ten_tk=sdt.strip(),
        mat_khau=matkhau.strip(),
        sdt=sdt,
    )
    db.session.add(u)
    db.session.flush()
    kh = KhachHang(ma_khach_hang=u.ma_nguoi_dung)
    db.session.add(kh)
    db.session.commit()
    tao_phieu_dtq(ma_phong,thoi_luong,gio_bat_dau,so_luong,tien_tam_tinh, kh.ma_khach_hang, ma_nv)

def lay_nguoi_dung_bang_so_dien_thoai(num):
    return NguoiDung.query.filter_by(sdt=num, vai_tro=VaiTroNguoiDung.CUSTOMER).first()

def xet_nguoi_dung_bang_so_dien_thoai(num):
    return NguoiDung.query.filter_by(sdt=num).first()


def doanh_thu_theo_ngay(ngay_chon=None, lp=None):
    ket_qua = []
    if not ngay_chon:
        ngay_chon = datetime.now().date()
    else:
        ngay_chon = datetime.strptime(ngay_chon, '%Y-%m-%d').date()
    query_phong = Phong.query
    if lp:
        query_phong = query_phong.filter_by(ma_loai_phong=lp)
    phongs = query_phong.all()
    for p in phongs:
        phieus = db.session.query(TongHoaDon).join(PhieuDatPhong).filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            func.date(PhieuDatPhong.gio_bat_dau) == ngay_chon,
            PhieuDatPhong.tinh_trang_dp == TinhTrangDatPhong.USED,
            TongHoaDon.da_thanh_toan == True
        ).all()
        tong_tien = sum([hd.tong_tien for hd in phieus if hd.tong_tien])
        ket_qua.append({
            "phong": p.ten_phong,
            "so_phieu": len(phieus),
            "doanh_thu": tong_tien
        })
    return ket_qua

def doanh_thu_theo_thang(thang_nam=None, lp=None):
    ket_qua = []
    if not thang_nam:
        now = datetime.now()
        nam = now.year
        thang = now.month
    else:
        nam, thang = map(int, thang_nam.split('-'))
    query_phong = Phong.query
    if lp:
        query_phong = query_phong.filter_by(ma_loai_phong=lp)
    phongs = query_phong.all()
    for p in phongs:
        phieus = db.session.query(TongHoaDon).join(PhieuDatPhong).filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            func.month(PhieuDatPhong.gio_bat_dau) == thang,
            func.year(PhieuDatPhong.gio_bat_dau) == nam,
            PhieuDatPhong.tinh_trang_dp == TinhTrangDatPhong.USED,
            TongHoaDon.da_thanh_toan == True
        ).all()

        tong_tien = sum([hd.tong_tien for hd in phieus if hd.tong_tien])
        ket_qua.append({
            "phong": p.ten_phong,
            "so_phieu": len(phieus),
            "doanh_thu": tong_tien
        })
    return ket_qua

def doanh_thu_tuy_chinh(bd=None, kt=None, lp=None):
    ket_qua = []
    query_phong = Phong.query
    if lp:
        query_phong = query_phong.filter_by(ma_loai_phong=lp)
    phongs = query_phong.all()
    for p in phongs:
        phieus = db.session.query(TongHoaDon).join(PhieuDatPhong).filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            and_(
                func.date(PhieuDatPhong.gio_bat_dau) >= bd,
                func.date(PhieuDatPhong.gio_bat_dau) <= kt
            ),
            PhieuDatPhong.tinh_trang_dp == TinhTrangDatPhong.USED,
            TongHoaDon.da_thanh_toan == True
        ).all()

        tong_tien = sum([hd.tong_tien for hd in phieus if hd.tong_tien])
        ket_qua.append({
            "phong": p.ten_phong,
            "so_phieu": len(phieus),
            "doanh_thu": tong_tien
        })

    return ket_qua

def xu_huong_su_dung_ngay(ngay = None, lp=None):
    if not ngay:
        ngay = datetime.now().date()
    else:
        ngay = datetime.strptime(ngay, '%Y-%m-%d').date()
    query_phong = Phong.query
    if lp:
        query_phong = query_phong.filter_by(ma_loai_phong=lp)
    phongs = query_phong.all()
    for p in phongs:
        p.so_phieu = PhieuDatPhong.query.filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            func.date(PhieuDatPhong.gio_bat_dau) == ngay).count()
    return phongs

def xu_huong_su_dung_thang(thang_nam=None, lp=None):
    if not thang_nam:
        now = datetime.now()
        nam = now.year
        thang = now.month
    else:
        nam, thang = map(int, thang_nam.split('-'))
    query_phong = Phong.query
    if lp:
        query_phong = query_phong.filter_by(ma_loai_phong=lp)
    phongs = query_phong.all()
    for p in phongs:
        p.so_phieu = PhieuDatPhong.query.filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            func.month(PhieuDatPhong.gio_bat_dau) == thang,
            func.year(PhieuDatPhong.gio_bat_dau) == nam).count()
    return phongs

def xu_huong_su_dung_tuy_chinh(bd=None, kt=None, lp=None):
    bd = datetime.strptime(bd, '%Y-%m-%d').date()
    kt = datetime.strptime(kt, '%Y-%m-%d').date()
    query_phong = Phong.query
    if lp:
        query_phong = query_phong.filter_by(ma_loai_phong=lp)
    phongs = query_phong.all()
    for p in phongs:
        p.so_phieu = PhieuDatPhong.query.filter(
            PhieuDatPhong.ma_phong == p.ma_phong,
            func.date(PhieuDatPhong.gio_bat_dau).between(bd, kt)
        ).count()
    return phongs


if __name__=="__main__":
    with app.app_context():
        print("ok")

    # khach_hang = relationship("KhachHang", back_populates="nguoi_dung", cascade="all", lazy=True)
    # nhan_vien = relationship("NhanVien", back_populates="nguoi_dung", cascade="all", lazy=True)