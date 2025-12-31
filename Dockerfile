# Utilise l'image runtime officielle
FROM quay.io/astronomer/astro-runtime:10.0.0

# Copier requirements.txt dans l'image
COPY requirements.txt /tmp/requirements.txt

# Installer les packages requis
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copier le backend et les fichiers nécessaires
COPY backend /app/backend
COPY include/ /include/

# Créer la base de données SQLite pendant le build afin que les DAGs
# trouvent les tables (recipes, etc.) dans le conteneur.
RUN python /app/backend/scripts/create_db.py || echo "create_db.py exited with non-zero code"

# S'assurer que le fichier DB est disponible à l'emplacement attendu par les DAGs
RUN mkdir -p /usr/local/airflow/backend && \
	if [ -f /app/backend/nutrition.db ]; then cp /app/backend/nutrition.db /usr/local/airflow/backend/nutrition.db; fi

# Exposer ports (si besoin)
EXPOSE 8080 8000
