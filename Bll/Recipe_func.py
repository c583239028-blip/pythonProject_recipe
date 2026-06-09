from flask import jsonify, request ,current_app
from Dal.User_schema import User
from models import save,db
import re
from flask_bcrypt import Bcrypt
import hashlib
from functools import wraps
from PIL import Image, ImageOps,ImageFilter,ImageEnhance
import uuid
import os
from Dal.Recipe_schema import Recipe
from Dal.Ingredient_schema import IngredientEntry
from Bll.ingredient_func import normalize_word,translation_dict
import  json

#ישמש כדקורטור לבדוק האם רשאי להעלות מתכונים
def upload1(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_Email = request.json.get("Email")
        user = User.query.filter_by(Email=user_Email).first()
        if not user or (not user.is_approved_uploader and user.role != 'Admin'):
            return jsonify({"message": "שגיאה: אין לך הרשאה להעלות מתכונים"}), 403
        return f(*args, **kwargs)
    return decorated_function

def upload(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_Email = request.form.get("Email")
        user = User.query.filter_by(Email=user_Email).first()
        if not user or (not user.is_approved_uploader and user.role != 'Admin'):
            return jsonify({"message": "שגיאה: אין לך הרשאה להעלות מתכונים"}), 403
        return f(*args, **kwargs)
    return decorated_function

def add_recipe(user_id, title, category, recipe_type, instructions, image_file, ingredients):
    if not image_file or image_file=="none" or image_file==None:
        return jsonify({"message": "נא לצרף תמונה"}), 400
    try:
        ingredients = json.loads(ingredients)
        unique_name = str(uuid.uuid4()) + ".jpg"
        image = Image.open(image_file)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        original_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
        image.save(original_path)
        variations = []
        with Image.open(original_path) as img:
            rot_name = "rot_" + unique_name
            a=img.rotate(90).save(os.path.join(current_app.config['UPLOAD_FOLDER'], rot_name))
            variations.append(rot_name)

            bw_name = "bw_" + unique_name
            ImageOps.grayscale(img).save(os.path.join(current_app.config['UPLOAD_FOLDER'], bw_name))
            variations.append(bw_name)

            flip_name = "flip_" + unique_name
            ImageOps.mirror(img).save(os.path.join(current_app.config['UPLOAD_FOLDER'], flip_name))
            variations.append(flip_name)

            blur_name = "blur_" + unique_name
            img.filter(ImageFilter.BLUR).save(os.path.join(current_app.config['UPLOAD_FOLDER'], blur_name))
            variations.append(blur_name)

            sharpen_name = "sharpen_" + unique_name
            img.filter(ImageFilter.SHARPEN).save(os.path.join(current_app.config['UPLOAD_FOLDER'], sharpen_name))
            variations.append(sharpen_name)

            color_name = "color_" + unique_name
            enhancer = ImageEnhance.Color(img)
            img_enhanced = enhancer.enhance(1.5)  # שינוי ערך זה כדי לשנות את עוצמת הצבע
            img_enhanced.save(os.path.join(current_app.config['UPLOAD_FOLDER'], color_name))
            variations.append(color_name)
        new_recipe = Recipe(
            title=title,
            type=recipe_type,
            instructions=instructions,
            user_id=user_id,
            image_path=unique_name,
            category=category,
            variation_paths=json.dumps(variations)

        )
        save(new_recipe)

        for ingredient in ingredients:
            new_ingredient = IngredientEntry(
                product=ingredient['product'],
                amount=ingredient['amount'],
                unit=ingredient['unit'],
                recipe_id=new_recipe.id
            )
        save(new_ingredient)

        return jsonify({"message": f"המתכון ו-6 {new_recipe.id}הווריאציות נשמרו בהצלחה!"}), 201

    except Exception as e:
        return jsonify({"message": f"שגיאה בעיבוד התמונה: {str(e)}"}), 500

#ישמש כדקורטור לבדוק האם המתכון שלו
def hasRecipe(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
     #   user_Email = request.json.get("Email")
        user_id = request.json.get("user_id")
        #user = User.query.filter_by(Email=user_Email).first()
      #  user_id=user.id
        recipe_id=request.json.get("recipe_id")
        recipe = Recipe.query.get(recipe_id)
        if recipe.user_id != user_id:
            return jsonify({"message": "אין לך הרשאה למחוק את המתכון"}), 403
        return f(*args, **kwargs)
    return decorated_function


def delete_recipe(recipe_id):
    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"message": "המתכון לא נמצא"}), 404
    try:
        IngredientEntry.query.filter_by(recipe_id=recipe_id).delete()
        db.session.delete(recipe)
        db.session.commit()
        return jsonify({"message": f"המתכון '{recipe.title}' וכל רכיביו נמחקו בהצלחה "}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"שגיאה : {str(e)}"}), 500

from flask import jsonify
import json

#פונקציה המחזירה את כל המתכונים
def get_all_recipes(data):
    all_recipes = Recipe.query.all()
    category=data.get("category")
    if category:
        all_recipes=Recipe.query.filter_by(category=category).all()
    output = []
    for recipe in all_recipes:
        recipe_ingredients = list(set(ing.product for ing in recipe.ingredients))  # המרת הסט לרשימה
        recipe_data = {
            'id': recipe.id,
            'title': recipe.title,
            'type': recipe.type,
            'recipe_ingredients': json.dumps(recipe_ingredients),
            'category':recipe.category,
            'image': recipe.image_path,
            'variations': recipe.variation_paths
        }
        output.append(recipe_data)
    return jsonify(output)

# פונקציה שאחראית על הנירמול
def translate_and_normalize(ingredients):
    normalized_translated = []
    for ingredient in ingredients:
        normalized = normalize_word(ingredient)
        translated = normalize_word(translation_dict.get(normalized, normalized))
        normalized_translated.append(translated)
    return normalized_translated

#פונקציה הבודקת רמת התאמה של המוצרים לכל מתכון
def search_by_ingredients(user_ingredients_list):
    user_ingredients_list = translate_and_normalize(user_ingredients_list)
    user_ingredients_set = set(user_ingredients_list)
    results = []
    all_recipes = Recipe.query.all()

    for recipe in all_recipes:
        recipe_ingredients = set(normalize_word(ing.product) for ing in recipe.ingredients)
        recipe_ingredients = translate_and_normalize(recipe_ingredients)

        if not recipe_ingredients:
            continue
        common_ingredients = user_ingredients_set & set(recipe_ingredients)
        score = len(common_ingredients) / len(recipe_ingredients)

        if score >= 0.2:
            results.append({
                "id": recipe.id,
                "category": recipe.category,
                "title": recipe.title,
                "score": round(score * 100, 2),
                "matching_ingredients": list(common_ingredients)
            })

    results.sort(key=lambda x: x['score'], reverse=True)

    return jsonify(f"{results}{user_ingredients_list}")
