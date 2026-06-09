import sqlite3

# התחבר לקובץ SQLite
connection = sqlite3.connect('recipes.db')

# צור אובייקט של קרסר
cursor = connection.cursor()

# קבל את רשימת הטבלאות
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables:", tables)

# לדוגמה, לקרוא נתונים מטבלה מסוימת
cursor.execute("SELECT * FROM your_table_name;")
rows = cursor.fetchall()

# הצג את הנתונים
for row in rows:
    print(row)

# סגור את החיבור
connection.close()
