import sqlite3

# Utilise le chemin absolu
db_path = r"C:\Users\LENOVO\Downloads\assistant_nutritionnelML\assistant_nutritionnelA\assistant_nutritionnelAI\backend\nutrition.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Lister toutes les tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables dans la base :", tables)

# Afficher les données de chaque table
for table in tables:
    table_name = table[0]
    print(f"\nDonnées de la table {table_name} :")
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    for row in rows:
        print(row)

conn.close()
