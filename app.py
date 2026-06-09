import os
import uuid
import json
from functools import wraps
# from PIL import Image, ImageOps
from flask import Flask, request, jsonify , send_from_directory
# from models import User, Recipe, IngredientEntry, Rating, db
from flask import jsonify
from models import db
from Bll.User_func import addUser, login1, want_uploder, wantUploder, isAdmin, role1, approve_user
from Bll.Recipe_func import add_recipe, upload, delete_recipe,hasRecipe,get_all_recipes,search_by_ingredients
from flask import Flask
app = Flask(__name__)
basedir = os.path.abspath(os.path.dirname(__file__))

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'recipes.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(basedir, 'uploads')
db.init_app(app)

with app.app_context():
    db.create_all()

####################################################################################

#בדיקת שרת פעיל
@app.route('/')
def home():
    return "השרת של פלטפורמת המתכונים פועל!"

####################################################################################

# פונקציה להרשמה
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    return addUser(data)

####################################################################################

# פונקציה לכניסה
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    return login1(data)


####################################################################################

# פונקציה לבקש להעלות מתכונים
@app.route('/want_uploder', methods=['POST'])
def user_want_uploder():
    data = request.get_json()
    return want_uploder(data)

###################################################################################

# משתמש רוצה לדעת מה הרול שלו
@app.route('/role', methods=['POST'])
def role():
    data = request.get_json()
    return role1(data)

####################################################################################

# המנהל רוצה לדעת מי רוצה להיות מאופשר להעלת מתכונים
@app.route('/admin/ask_uploder', methods=['POST'])
@isAdmin
def admin_ask_uploder():
    data = request.get_json()
    return wantUploder()

####################################################################################

# אישור למשתמש לעלות מתכונים
@app.route('/admin/approve_user/<int:user_id>', methods=['POST'])
@isAdmin
def admin_approve_user(user_id):
    data=request.get_json()
    return approve_user(user_id)

####################################################################################

@app.route('/add_recipe', methods=['POST'])
@upload
def add_recipe1():
    user_id = request.form.get('User-ID')
    title = request.form.get('title')
    category = request.form.get('category')
    recipe_type = request.form.get('type')
    instructions = request.form.get('instructions')
    image_file = request.files.get('image')  # אם אתה שולח קובץ
    ingredients = request.form.get('ingredients')
    return add_recipe(user_id, title, category, recipe_type, instructions, image_file, ingredients)

####################################################################################

# פונקציית ניהול מנהל - מחיקת מתכון
@app.route('/admin/delete_recipe/<int:recipe_id>', methods=['DELETE'])
@isAdmin
def admin_delete_recipe(recipe_id):

    return delete_recipe(recipe_id)


####################################################################################

#מחיקת מתכון ע"י מי שהעלה אותו
@app.route('/delete_recipe/<int:recipe_id>', methods=['DELETE'])
@hasRecipe
def user_delete_recipe(recipe_id):
    user_id=request.get_json('user_id')
    return delete_recipe(recipe_id)


####################################################################################

# # פונקציה להצגת המתכונים
# @app.route('/recipes', methods=['GET'])
# def allrecipes():
#     return get_all_recipes()

####################################################################################

# פונקציה להצגת המתכונים הכל או קטגוריה מסוימת בקטגוריה מסוימת
@app.route('/recipes', methods=['POST'])
def allrecipes():
    data=request.get_json()
    return get_all_recipes(data)


####################################################################################

 # אלגוריתם חיפוש חכם לפי רכיבים
@app.route('/search_by_ingredients', methods=['POST'])
def search_by_ingredient():
    data = request.get_json()
    user_ingredients_list = data.get('ingredients', [])
    return search_by_ingredients(user_ingredients_list)

#
if __name__ == '__main__':
    app.run(debug=True)
