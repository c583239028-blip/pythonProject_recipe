from models import BaseModel,db

class IngredientEntry(BaseModel):
    product = db.Column(db.String(50), nullable=False)  
    amount = db.Column(db.Float)
    unit = db.Column(db.String(20))  
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipe.id'), nullable=False)
