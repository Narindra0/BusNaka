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

# Créer le dossier pour la base de données persistante
RUN mkdir -p /data

# Changer les permissions pour le dossier data
RUN chmod 777 /data

# Exposer le port
EXPOSE 8080

# Commande pour démarrer l'application
CMD ["python", "server.py"]
