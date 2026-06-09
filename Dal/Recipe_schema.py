from models import BaseModel,db
# from Ingredient_schema import IngredientEntry
class Recipe(BaseModel):
    title = db.Column(db.String(100), nullable=False)
    image_path = db.Column(db.String(180))  
    variation_paths = db.Column(db.Text)
    type = db.Column(db.String(20))
    category=  db.Column(db.String(20))
    instructions = db.Column(db.Text)  
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))  

    # קשר One-to-Many 
    ingredients = db.relationship('IngredientEntry', backref='recipe', lazy=True)