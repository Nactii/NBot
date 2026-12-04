# Image Docker de NBot, le bot de Nactimel's Server 🥛
FROM python:3.12-slim

# PYTHONUNBUFFERED : les messages du bot arrivent tout de suite dans « docker logs »
# NBOT_TOUJOURS_EN_LIGNE : sur un serveur, NBot ne s'arrête jamais après la configuration
# NBOT_DONNEES : où garder aura.json (classement, anniversaires, défi du jour), à monter en volume
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    NBOT_TOUJOURS_EN_LIGNE=1 \
    NBOT_DONNEES=/data

# tzdata : l'heure de Paris (défi du jour, anniversaires, saisons), même si le serveur est en UTC
RUN pip install "discord.py>=2.4,<3" tzdata

# Le bot ne tourne pas en root
RUN useradd --create-home nbot && mkdir /data && chown nbot /data
WORKDIR /app
COPY setup_serveur.py .
USER nbot

VOLUME /data

# « docker stop » envoie l'équivalent de Ctrl+C : NBot se déconnecte proprement
STOPSIGNAL SIGINT

CMD ["python", "setup_serveur.py"]
