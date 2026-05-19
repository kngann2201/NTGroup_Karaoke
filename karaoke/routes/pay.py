from datetime import datetime, timedelta
import cloudinary.uploader
import requests
from flask import render_template, request, redirect, jsonify, session, url_for, Flask, Blueprint, current_app
from flask_login import current_user
from time import time
import json, hmac, hashlib, urllib.request, urllib.parse, random
from karaoke import dao, db

pay_bp = Blueprint("pay", __name__)


@pay_bp.route('/tao-thanh-toan', methods=['post'])
def tao_thanh_toan():
    info_book = session.get('phieu_thanh_toan')
    if not info_book :
        return redirect('/pay-fail')
    config = current_app.config
    transID = random.randrange(1000000)
    app_trans_id = "{:%y%m%d}_{}".format(datetime.today(), transID)
    r = dao.tao_phieu_dp(info_book['data_dat'], info_book['ma_phong'],True)
    ma_phieu_dp = dao.lay_ma_phieu_dp(r.ma_khach_hang,r.ngay_tao)
    info_book["ma_phieu_dp"] = ma_phieu_dp.ma_phieu_dp
    info_book["app_trans_id"] = app_trans_id
    session['phieu_thanh_toan']=info_book
    print(info_book)
    order = {
        "app_id": config["ZALOPAY_APP_ID"],
        "app_trans_id": app_trans_id,
        "app_user": str(current_user.ma_nguoi_dung),
        "app_time": int(round(time() * 1000)),
        "embed_data":  json.dumps({"redirecturl": f"{config['NGROK_URL']}/dat-phong-truoc"}),
        "item": json.dumps([{}]),
        "amount": int(info_book['data_dat']['tam_tinh']),
        "description": "Thanh toán cho hóa đơn đặt phòng #" + str(transID),
        "bank_code": "",
        "expire_duration_seconds":300,
        "callback_url": f"{config['NGROK_URL']}/callback/{ma_phieu_dp}"
    }

    data = "{}|{}|{}|{}|{}|{}|{}".format(order["app_id"], order["app_trans_id"], order["app_user"],
                                         order["amount"], order["app_time"], order["embed_data"], order["item"])

    order["mac"] = hmac.new(config['ZALOPAY_KEY1'].encode(), data.encode(), hashlib.sha256).hexdigest()

    response = urllib.request.urlopen(url=config['ZALOPAY_CREATE_URL'], data=urllib.parse.urlencode(order).encode())
    result = json.loads(response.read())

    # for k, v in result.items():
    #     print("{}: {}".format(k, v))
    if str(result["return_code"]) == "1":
        return redirect(result["order_url"])
    else:
        return redirect("/pay-fail")


@pay_bp.route('/callback/<ma_phieu_dp>', methods=['post'])
def callback(ma_phieu_dp):
    result = {}
    config = current_app.config
    if request.method.__eq__("post"):
        try:
            cbdata = request.json
            mac = hmac.new(config['ZALOPAY_KEY2'].encode(), cbdata['data'].encode(), hashlib.sha256).hexdigest()
            if mac != cbdata['mac']:
                result['return_code'] = -1
                result['return_message'] = 'Thanh toán thất bại'
                dao.xoa_phieu(ma_phieu_dp)
            else:
                dataJson = json.loads(cbdata['data'])
                result['return_code'] = 1
                result['return_message'] = 'Thanh toán thành công'
                result['data'] = dataJson
                dao.tao_thanh_toan_dpt(dataJson['app_trans_id'],ma_phieu_dp,dataJson["zp_trans_id"],"DEPOSIT")
        except Exception as e:
            result['return_code'] = 0
            result[' e'] = str(e)
            return jsonify({"success": False})
    return jsonify(result)


@pay_bp.route('/order-status/<app_trans_id>', methods=['post'])
def order_status(app_trans_id):
    config = current_app.config
    params = {
        "app_id": config["ZALOPAY_APP_ID"],
        "app_trans_id": app_trans_id
    }
    data = "{}|{}|{}".format(config["ZALOPAY_APP_ID"], params["app_trans_id"], config["ZALOPAY_KEY1"])
    params["mac"] = hmac.new(config['ZALOPAY_KEY1'].encode(), data.encode(), hashlib.sha256).hexdigest()

    response = urllib.request.urlopen(url=config["ZALOPAY_SATUS_URL"], data=urllib.parse.urlencode(params).encode())
    result = json.loads(response.read())

    return result

@pay_bp.route('/check', methods=['get'])
def check():
    info_book = session.get('phieu_thanh_toan')
    print(info_book)
    if 'app_trans_id' in info_book:
        print(info_book)
        result = order_status(info_book['app_trans_id'])
        if str(result['return_code']) != "1":
            # dao.them_dat_phong(info_book['data_dat'], info_book['ma_phong'], True,app_trans_id,result['zp_trans_id'])
            dao.xoa_phieu(info_book['ma_phieu_dp'])
        else:
            if dao.lay_phieu_tt_bang_madpt(info_book['ma_phieu_dp']) == None:
                dao.tao_thanh_toan_dpt(info_book['app_trans_id'],info_book['ma_phieu_dp'],result['zp_trans_id'],"DEPOSIT")
            del session['dat_phong_data']
            session['mess']="Da dat phong thanh cong"
    del session['phieu_thanh_toan']
    return redirect(url_for('customer.dat_phong_truoc'))

@pay_bp.route('/pay/refund/<int:ma_phieu_dp>', methods=['put'])
def refund(ma_phieu_dp):
    print(ma_phieu_dp)
    phieu = dao.lay_phieu_dat_bang_ma_phieu(ma_phieu_dp)
    phieu_tt = dao.lay_phieu_tt_bang_madpt(ma_phieu_dp)
    config = current_app.config
    timestamp = int(round(time() * 1000))
    uid = "{}{}".format(timestamp, random.randint(111, 999))
    order = {
        "app_id": config["ZALOPAY_APP_ID"],
        "m_refund_id": "{:%y%m%d}_{}_{}".format(datetime.today(), config["ZALOPAY_APP_ID"], uid),
        "timestamp": timestamp,
        "zp_trans_id": str(phieu_tt.ma_zalopay),
        "amount": int(phieu.tien_tam_tinh),
        "description": "Huy dat phong",
    }
    data = "{}|{}|{}|{}|{}".format(order["app_id"], order["zp_trans_id"], order["amount"], order["description"],order["timestamp"])
    order["mac"] = hmac.new(config['ZALOPAY_KEY1'].encode(), data.encode(), hashlib.sha256).hexdigest()
    response = urllib.request.urlopen(url=config["ZALOPAY_REFUND_URL"], data=urllib.parse.urlencode(order).encode())
    print(order)
    result = json.loads(response.read())
    print(result)
    code=result["return_code"]
    if code == 1 or code == 3:
        dao.tao_thanh_toan_dpt(result["refund_id"],ma_phieu_dp,phieu_tt.ma_zalopay,"REFUND")
        h = dao.huy_phieu(phieu)
        if h:
            if code == 1:
                return jsonify({"status": "success", "message": "Đơn hàng đã hủy và hoàn tất hoàn tiền"})
            else:
                dao.set_trinh_trang_ptt(result["refund_id"])
                return jsonify({"status": "success", "message": "Đơn hàng đã hủy vui lòng chờ hoàn tiên"})
    return jsonify({"status": "fail", "message": "Lỗi khi hủy"})
    # return render_template('customer/popup.html', msg="Hệ thống đang bận, vui lòng thử lại sau!")

@pay_bp.route('/pay-fail', methods=['post'])
def pay_fail():
    return