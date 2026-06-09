from flask import jsonify, request
from Dal.User_schema import User
from models import save,db
import re
from flask_bcrypt import Bcrypt
import hashlib
from functools import wraps

bcrypt = Bcrypt()

#בדיקת תקינות למייל
def validEmail(email):
        """בדיקת פורמט אימייל"""
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        return re.match(email_regex, email)


#הצפנת סיסמא
#הצפנת סיסמא
def hashPw(password):
     return hashlib.sha256(str(password).encode()).hexdigest()

# הוספת משתמש חדש למערכת
def addUser(data):
    if not validEmail(data.get('Email')):
        return jsonify({"message": "אימייל  שגוי"}), 401
    # has_user= User.query.get(user_id)
    new_user = User()
    new_user.name = data.get('Name')
    new_user.Email = data.get('Email')
    password=data.get('password')
    new_user.password = hashPw(data.get('password'))
    role= data.get('Role')
    new_user.role = 'Reader'
    if role and password=="Admin":
        new_user.role = 'Admin'
    new_user.is_approved_uploader = False
    save(new_user)
    return jsonify({"message": f" {new_user.id}{new_user.role}! נרשמת בהצלחה"}), 201


# כניסה למערכת בדיקה אם הנתונים קימים ונכונים
def login1(data):
    email = data.get('Email')
    password = hashPw(data.get('password'))
    user = User.query.filter_by(Email=email).first()
    if user and user.password == password:
        return jsonify({"message": f"{email}!"}), 200
    return jsonify({"message": f"אימייל או סיסמה שגויים"}), 401

#בקשה להיות רשאי להעלת מתכונים
def want_uploder(data):
    user_Email = data.get("Email")
    user_password = hashPw(data.get('password'))
    user= User.query.filter_by(Email=user_Email).first()
    if user:
        user.is_approved_uploader = True
        db.session.commit()
    else:
        return jsonify({"message": "User not found"}), 404

    return jsonify({"message": "הבקשה נשמרה ותעובר למנהל"}), 200


#בקשה להיות רשאי להעלת מתכונים
def role1(data):
    user_Email = data.get("Email")
    user= User.query.filter_by(Email=user_Email).first()
    if user:
        return jsonify({"message": f"{user.role}"}), 404

    return jsonify({"message": "המשתמש לא נמצא"}), 200


#Admin

#ישמש כדקורטור לבדוק האם מנהל
def isAdmin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_Email = request.json.get("Email")
        user = User.query.filter_by(Email=user_Email).first()
        if not user or user.role != 'Admin':
            return jsonify({"message": "נדרשת הרשאת מנהל"}), 403
        return f(*args, **kwargs)
    return decorated_function


#מנהל רוצה לראות מי ביקש להיות יכול להעלות מתכונים
def wantUploder():
    users = User.query.all()
    return [user.id for user in users if user.role == 'Reader' and user.is_approved_uploader]

#משתמש יוכל מעתה להעלות מתכונים
def approve_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "משתמש לא נמצא"}), 404
    user.is_approved_uploader = True
    user.role="upload"
    save(user)
    return jsonify({"message": f"המשתמש {user.Email} אושר בהצלחה!"})







    