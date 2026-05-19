from functools import wraps
from flask import redirect
from flask_login import current_user

from karaoke.models import VaiTroNguoiDung


def anonymous_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if current_user.is_authenticated:
            if current_user.vai_tro == VaiTroNguoiDung.CUSTOMER:
                return redirect('/')
            elif current_user.vai_tro == VaiTroNguoiDung.EMPLOYEE:
                return redirect('/nhan-vien')
        return f(*args, **kwargs)

    return decorated_func