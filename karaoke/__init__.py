from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:25052005Thao%40@localhost/karadb?charset=utf8mb4'
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
app.config['SECRET_KEY'] = 'suhtiwnetseveytneewtadyreveeyppahswt'

app.config['ZALOPAY_APP_ID'] = 2553
app.config['ZALOPAY_KEY2'] = "kLtgPl8HHhfvMuDHPwKfgfsY4Ydm9eI"
app.config['ZALOPAY_KEY1'] = "PcY4iZIKFCIdgZvA6ueMcMHHUbRLYjPL"
app.config['ZALOPAY_CREATE_URL'] = "https://sb-openapi.zalopay.vn/v2/create"
app.config['ZALOPAY_SATUS_URL'] =  "https://sb-openapi.zalopay.vn/v2/query"
app.config['ZALOPAY_REFUND_URL'] =  "https://sb-openapi.zalopay.vn/v2/refund"
app.config['NGROK_URL'] = "https://88e0fc443cd9.ngrok-free.app"


cloudinary.config(cloud_name='dkzxdp1gi',
                  api_key='889343733763378',
                  api_secret='AfqkwYpSy0i8oRU4XN4bRC-5qIg')

db = SQLAlchemy(app)
login = LoginManager(app)