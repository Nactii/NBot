# NBot — le bot de Nactimel's Server 🥛

Un seul script Python, `setup_serveur.py` (discord.py). Au démarrage, il configure le serveur
Discord (rôles, salons, permissions, messages, AutoMod…), puis il reste en ligne :

- battles et duels d'aura (`/battle`), avec un classement par saisons et un rôle pour le n°1 ;
- un défi du jour à 18 h, qui rapporte de l'aura au gagnant ;
- la carte `/aura` : l'aura, le rang, les victoires et le palmarès de chacun ;
- `/lfg` pour chercher des joueurs dans la section Gaming, avec un bouton « Je viens » ;
- les anniversaires (`/anniversaire`), souhaités à 9 h dans #🎂・anniversaires ;
- un mot du matin à 6 h dans #☀️・happiness : une phrase ou une citation différente chaque jour,
  et un membre tagué au hasard (« @X est incroyable ! ») ;
- un concours de temps de jeu chaque semaine (`/temps-de-jeu`), podium le lundi dans #💭・autres-sujets ;
- historique dans #logs (messages supprimés ou modifiés, arrivées, départs, sanctions…) ;
- garde des droits : si quelqu'un change les droits d'un rôle, NBot les remet aussitôt.

Pas de port à ouvrir : c'est le bot qui se connecte à Discord.

## Lancer

1. `git clone https://github.com/Nactii/NBot.git` (ou en SSH :
   `git clone git@github.com:Nactii/NBot.git`), puis `cd NBot`.
2. `docker compose up -d --build`
3. `docker compose logs -f` pour voir la configuration se faire (Ctrl+C quitte les logs, pas le bot).

Sans compose :

```
docker build -t nbot .
docker run -d --name nbot --restart unless-stopped --env-file .env -v nbot-donnees:/data nbot
```

## Bon à savoir

- **Un seul exemplaire à la fois** : si NBot tourne aussi ailleurs (sur le PC de Nactimel par
  exemple), tout est fait en double.
- **Mise à jour** : `git pull`, puis `docker compose up -d --build`. Au démarrage, le script
  réapplique la configuration du serveur Discord.
- **Données** : tout est dans le volume, en `/data/aura.json` (classement, palmarès,
  anniversaires, défi du jour en cours). Ne le supprime pas. Pour reprendre celui de Nactimel :
  `docker cp aura.json nbot:/data/aura.json`, puis `docker compose restart`.
- **Heures** : les saisons (chaque mois), le défi du jour (18 h) et les anniversaires (9 h) sont à
  l'heure de Paris, quel que soit le fuseau du serveur (`tzdata` est installé dans l'image). Si
  NBot était arrêté à l'heure dite, il rattrape dès qu'il redémarre.
- **Commandes slash** (`/battle`, `/aura`, `/lfg`, `/anniversaire`) : enregistrées sur le serveur
  Discord à chaque démarrage. Si les logs disent « commandes slash pas enregistrées », Nactimel doit
  réinviter NBot avec les cases « bot » et « applications.commands » cochées (Developer Portal →
  OAuth2 → URL Generator).
- Image `python:3.12-slim`, le bot ne tourne pas en root, et `docker stop` envoie SIGINT pour qu'il
  se déconnecte proprement.
- Les intents privilégiés (SERVER MEMBERS et MESSAGE CONTENT) doivent être activés dans le
  Developer Portal, sinon le bot s'arrête au démarrage avec un message qui le dit.
  PRESENCE INTENT sert au concours de temps de jeu : s'il n'est pas activé, NBot démarre quand
  même, sans le concours.
- **Tests** (pour qui modifie le script) : `python3 -I tests/test_nbot.py`, hors ligne, avec un faux
  discord.py. Ils ne touchent ni à Discord ni à `aura.json`.
