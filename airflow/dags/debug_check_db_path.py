from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import os
import sqlite3

def debug_db_path():
    # Chemin utilisé dans tes DAGs
    db_path = "/usr/local/airflow/nutrition.db"

    print("=== DEBUG DB PATH ===")
    print("Chemin testé      :", db_path)
    print("Existe ?          :", os.path.exists(db_path))

    # Lister tous les fichiers .db dans le container
    print("\n=== LISTE DES .db TROUVÉS ===")
    for root, dirs, files in os.walk("/usr/local/airflow"):
        for f in files:
            if f.endswith(".db"):
                print(os.path.join(root, f))

    # Tester la table
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM recipes;")
        total = cursor.fetchone()[0]
        print("\nTOTAL LIGNES recipes =", total)
        conn.close()

with DAG(
    "debug_check_db_path",
    start_date=datetime(2024,1,1),
    schedule=None,
    catchup=False
) as dag:

    t = PythonOperator(
        task_id="debug_db",
        python_callable=debug_db_path
    )
