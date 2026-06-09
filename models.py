import json
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
class BaseModel(db.Model):
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True)

def save(self):
    try:
        db.session.add(self)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        raise e



