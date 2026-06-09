#מילון
translation_dict = {
"קמח": "Flour",
"סוכר": "Sugar",
 "מלח": "Salt",
 "פלפל שחור": "Black Pepper",
"שמן": "Oil",
"אבקת אפייה": "Baking Powder",
"סודה לשתייה": "Baking Soda",
"תמצית וניל": "Vanilla Extract",
"אורז": "Rice",
"פסטה": "Pasta",
"שימורים": "Canned Goods",
"בצל": "Onion",
"שום": "Garlic",
"עגבניה": "Tomato",
"מלפפון": "Cucumber",
"תפוח אדמה": "Potato",
"גזר": "Carrot",
"לימון": "Lemon",
"חלב": "Milk",
"חמאה": "Butter",
"ביצים": "Eggs",
"גבינה": "Cheese",
"יוגורט": "Yogurt",
"שמנת מתוקה": "Heavy Cream",
"עוף": "Chicken",
"בשר טחון": "Ground Beef",
"דג": "Fish",
"פטרוזיליה": "Parsley",
"כוסברה": "Cilantro",
"כמון": "Cumin",
"פפריקה": "Paprika",
"אורגנו": "Oregano"
}

#פונקציה שמורידה רווחים
def normalize_word(word):
    return ''.join(e for e in word if e.isalnum()).lower()
