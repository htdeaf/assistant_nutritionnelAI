import os
import sqlite3
import logging
import requests
from airflow.models.baseoperator import BaseOperator


class SqlFileOperator(BaseOperator):
    """
    Exécute un fichier SQL sur une base SQLite.
    Supporte les paramètres (INSERT/UPDATE).
    """

    def __init__(self, sql_file_path: str, conn_path: str, parameters=None, **kwargs):
        super().__init__(**kwargs)
        self.sql_file_path = sql_file_path
        self.conn_path = conn_path
        self.parameters = parameters or []
        self.logger = logging.getLogger(self.__class__.__name__)

    def execute(self, context):

        # Vérification fichier SQL
        if not os.path.exists(self.sql_file_path):
            raise FileNotFoundError(f"❌ Fichier SQL introuvable: {self.sql_file_path}")

        with open(self.sql_file_path, "r") as f:
            sql_query = f.read().strip()

        if not sql_query:
            self.logger.warning(f"⚠️ Fichier SQL vide : {self.sql_file_path}")
            return

        # Connexion SQLite
        conn = sqlite3.connect(self.conn_path)
        cursor = conn.cursor()

        try:
            # Exécution
            if self.parameters:

                # Plusieurs insertions
                if isinstance(self.parameters[0], (list, tuple)):
                    cursor.executemany(sql_query, self.parameters)

                # Un seul insert/update
                else:
                    cursor.execute(sql_query, self.parameters)
            else:
                cursor.execute(sql_query)

            conn.commit()
            self.logger.info(
                f"✅ SQL exécuté depuis {self.sql_file_path} — {cursor.rowcount} lignes affectées"
            )

        except Exception as e:
            conn.rollback()
            self.logger.error(f"❌ Erreur SQL : {e}")
            raise

        finally:
            cursor.close()
            conn.close()


# -------------------------------
#     OPERATEUR EDAMAM
# -------------------------------

class EdamamIngestOperator(BaseOperator):
    """
    Appelle l'API Edamam et renvoie les données de recettes.
    """

    def __init__(self, app_id: str, app_key: str, query: str, **kwargs):
        super().__init__(**kwargs)
        self.app_id = app_id
        self.app_key = app_key
        self.query = query

    def execute(self, context):

        url = "https://api.edamam.com/search"

        params = {
            "q": self.query,
            "app_id": self.app_id,
            "app_key": self.app_key,
            "from": 0,
            "to": 20
        }

        self.log.info(f"📡 Appel API Edamam avec query='{self.query}'")

        response = requests.get(url, params=params)

        if response.status_code != 200:
            raise Exception(f"❌ Erreur API Edamam : {response.status_code} — {response.text}")

        data = response.json()

        self.log.info(f"📦 {len(data.get('hits', []))} recettes récupérées depuis Edamam")

        return data.get("hits", [])
