from models import BaseModel, db
class User(BaseModel):
    Email = db.Column(db.String(100), unique=True, nullable=False) 
    password = db.Column(db.String(100), nullable=False) 
    name=db.Column(db.String(30), nullable=False)  
    role = db.Column(db.String(20), default='Reader')  
    is_approved_uploader = db.Column(db.Boolean, default=False) 

