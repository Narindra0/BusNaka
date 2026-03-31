FROM python:3.11-slim

WORKDIR /app

# Installer les dépendances système si nécessaires
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copier et installer les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY . .

# Script d'initialisation automatique
RUN chmod +x setup_flyio.py

# Créer le dossier pour la base de données persistante
RUN mkdir -p /data && chmod 777 /data

# Exposer le port
EXPOSE 8080

# Commande pour démarrer l'application (avec setup automatique)
CMD ["sh", "-c", "python setup_flyio.py && python server.py"]
