"""
Nactimel's Server 🥛 — configuration du serveur Discord et NBot, son bot
========================================================================

Lance-le quand tu changes la CONFIG ci-dessous : il configure le serveur (rôles, salons,
permissions, messages, réglages, questions d'arrivée, AutoMod), puis il s'arrête.
Pas besoin qu'il reste allumé : l'accueil des nouveaux passe par Discord lui-même, 24h/24 :
  • en arrivant, chacun répond à « Qu'est-ce qui t'intéresse ? » (l'Onboarding de Discord) :
    ça lui donne ses rôles et ouvre ses sections. Pour changer ensuite, on demande à un admin ;
  • il doit accepter les règles avant de pouvoir parler, réagir ou poster une image
    (le Rules Screening de Discord, à activer une fois à la main : le script explique comment).
Ce qui a besoin de NBot allumé : les duels et battles d'aura (/battle), le défi du jour, le
classement par saisons et le rôle 🗿 Légende de l'aura, la carte /aura, /lfg pour
chercher des joueurs, les anniversaires et l'historique de #logs.
Hébergé avec Docker (Dockerfile et README.md à côté du script), NBot reste en ligne 24h/24.
Sur un PC : mets RESTER_EN_LIGNE = True et laisse la fenêtre ouverte.

  • Il ne supprime JAMAIS rien : ce qui n'est pas dans la config est juste listé à la fin.
  • Un salon est reconnu par les lettres de son nom, sans emojis ni déco :
      « 💬・général » → « 🗨️・général » : même salon, il est juste renommé
      « 💬・général » → « 💬・blabla »   : nouveau salon
    Pour changer les mots sans perdre les messages (ou les membres d'un
    rôle), mets l'ancien nom dans "avant" : il sera renommé.

À faire une fois dans le Developer Portal (ton appli → Bot → Privileged Gateway Intents) :
active SERVER MEMBERS INTENT et MESSAGE CONTENT INTENT, puis Save Changes.

Installer : pip install -U discord.py
Lancer    : python setup_serveur.py
            (le token est lu dans la variable DISCORD_TOKEN, ou dans un fichier token.txt
            posé à côté du script, sinon il est demandé au lancement)
Docker    : docker compose up -d --build   (token dans le fichier .env, voir README.md)


NOTES POUR UNE IA (OU TOUTE PERSONNE) QUI REPREND CE SCRIPT
-----------------------------------------------------------
Lis ce bloc en entier avant de modifier quoi que ce soit.

Contexte
  • Serveur « Nactimel's Server🥛 », propriétaire : Nactimel. Il modifie surtout la CONFIG : elle
    doit rester simple à changer sans connaître Python, avec des explications en français.
    Sous Windows : `py setup_serveur.py` (testé avec discord.py 2.7.1).
  • Un seul fichier : la CONFIG en haut (ce que Nactimel modifie), le script en dessous.
  • Le bot (NBot) est invité avec la permission Administrateur (permissions=8).
  • Au départ, pas d'hébergement 24h/24 (le « plan B ») : l'accueil et les rôles passent par les
    fonctions intégrées de Discord, et le script peut se contenter de configurer.
  • Déc. 2026 : NBot est hébergé en Docker (Dockerfile, compose.yaml, .dockerignore,
    .env.exemple, README.md pour l'hébergeur, à côté du script). Dans le conteneur :
    NBOT_TOUJOURS_EN_LIGNE=1 force RESTER_EN_LIGNE (sinon Docker relancerait le script en
    boucle), NBOT_DONNEES=/data (volume) garde aura.json, le token vient de DISCORD_TOKEN
    (fichier .env, jamais dans l'image ni sur GitHub). Une fois hébergé, ne plus le lancer
    ailleurs en même temps.
  • Le code est sur un dépôt GitHub PUBLIC (Nactii/NBot). Pour changer la config : la nouvelle
    version va sur le dépôt, puis l'hébergeur fait « git pull » et « docker compose up -d
    --build », ce qui réapplique la config au démarrage. Comme tout le monde peut le lire :
    jamais de token, de .env, d'aura.json (.gitignore), ni d'informations personnelles sur
    quelqu'un, ni d'identifiant ou de lien d'invitation du serveur.

Ce que fait le script
  1. Configuration (on_ready → appliquer_*) : rôles (avec leurs droits) et leur ordre, catégories,
     salons, permissions, réglages (droits de @everyone, filtre -18, mode Communauté, salon des
     arrivées, questions d'arrivée = Onboarding), messages du bot (bienvenue, règles), AutoMod.
  2. Le Rules Screening (règles à accepter) ne se règle pas avec un bot : s'il n'est pas actif
     (feature MEMBER_VERIFICATION_GATE_ENABLED absente), le script affiche à la fin comment
     l'activer à la main, avec les règles de REGLES à recopier.
  3. Une fois la config faite, s'il reste en ligne (RESTER_EN_LIGNE, forcé dans Docker) :
     passer_en_ligne() enregistre les commandes slash (/battle, /aura, /lfg, /anniversaire) et le
     bouton « Je viens » de /lfg, puis lance la veille (tour_de_veille, chaque minute : saison,
     défi du jour, anniversaires, mot du matin). Et en continu : battles et duels d'aura (/battle ou !battle),
     classement par saisons et rôle 🗿 Légende de l'aura, 👍/👎 sous les propositions,
     historique dans #logs (HISTORIQUE_NBOT), et garde des droits : si les droits d'un rôle de
     la config (ou de @everyone) changent, il les remet aussitôt.

Règles voulues par le propriétaire
  • Ne JAMAIS supprimer automatiquement un salon, un rôle ou un message : seulement les lister.
  • Relancer sans changer la config = aucun appel qui modifie quelque chose (tout est comparé),
    sauf la synchro des commandes slash au démarrage en ligne (sans effet si elles n'ont pas
    changé). Le défi du jour et les anniversaires sont des rendez-vous quotidiens (une fois par
    jour, retenu dans aura.json pour ne jamais les refaire après un redémarrage).
  • Un élément est reconnu par cle() (lettres et chiffres sans accents). Pour renommer sans
    perdre l'historique ou les membres d'un rôle : nouveau nom + ancien nom dans "avant".
  • La config fait foi pour les noms, permissions, sujets, messages, réactions des messages du
    bot, l'ordre et les droits des rôles, ceux de @everyone et les questions d'arrivée :
    les changements faits à la main là-dessus sont écrasés.
  • Hiérarchie = ordre de ROLES (👑 Nactimel affiché au-dessus de 🛡️ Admins dans la liste de
    droite). Le rôle du bot (géré par Discord) doit rester au-dessus de tous.
  • 👑 Nactimel = administrateur. 🛡️ Admins = amis de confiance : modération + « Gérer les rôles »
    (DROITS_ADMINS, pour changer les rôles de quelqu'un), mais pas de gestion des salons ni du
    serveur. Gérer les rôles leur permet aussi de modifier les rôles sous le leur et les
    permissions des salons : le script remet tout comme dans la config à chaque lancement, et le
    journal d'audit garde la trace. Ils voient tout, mais ne peuvent ni écrire ni effacer dans #logs.
  • Accueil : QUESTION_ARRIVEE est obligatoire ; chaque réponse donne 🥛 Membre (+ Gaming, Tech
    ou Visionnage) et ajoute les salons de la section à la liste du membre. Nactimel GARDE cette
    question (il y tient). Discord laisse quand même chacun changer ses réponses dans « Salons
    et rôles » (impossible à bloquer) : on ne le mentionne simplement pas aux membres, #bienvenue
    dit de demander à un admin.
  • Visibilité : ACCUEIL, DISCUSSIONS et BOTS sont ouverts à tous (l'Onboarding exige au moins
    5 salons par défaut où @everyone peut voir ET écrire) ; GAMING, TECH et VISIONNAGE sont
    réservés à leur rôle ; ADMIN aux admins. Chaque section a un salon écrit et un vocal admins.
  • Droits = listes blanches. @everyone = DROITS_TOUT_LE_MONDE (voir, écrire, images, réagir,
    vocal, caméra, commandes de bots). Pas de fil, d'invitation, de sondage, de pseudo, de
    soundboard ni d'autocollants externes (les emojis d'autres serveurs sont autorisés, à la
    demande de Nactimel). Retirer un droit à @everyone le retire aussi
    aux Admins : DROITS_ADMINS doit le redonner.
  • Pas de -18, c'est sa priorité n°1 : filtre d'images de Discord sur tous les membres, aucun
    salon 18+ (ils échappent au filtre), AutoMod contenu sexuel + liens de sites -18, et rien ne
    peut être posté avant d'avoir accepté les règles (Rules Screening).
  • GAMING, TECH et VISIONNAGE ont un salon ⭐・recommandations-<section>.
  • Battle d'aura (#✨・battle-d’aura, dans DISCUSSIONS). Commande slash /battle (adversaire,
    adversaire2, adversaire3, durée au choix 15 s à 5 min), enregistrée sur le serveur à chaque
    démarrage en ligne (synchroniser_commandes) ; « !battle @pseudo 30 » marche aussi. Duel (un ou
    plusieurs adversaires) : NBot ping les défiés, qui ont DEFI_ATTENTE s pour cliquer ⚔️ sous son
    message ; quand tous ont accepté (ou à la fin du délai, avec ceux qui ont accepté), le chrono
    part. En duel, seuls les joueurs marquent, les spectateurs peuvent réagir à leurs posts.
    « !battle 30 » sans tag = battle ouverte à tout le salon. Une seule battle (ou défi en
    attente) à la fois par salon. Chrono de 15 à 300 s. Chaque photo, GIF (fichier ou menu GIF de
    Discord : liens des sites de SITES_GIF), autocollant ou émote (EMOTES_MAX par message) rapporte l'aura de AURA, avec
    1 chance sur 10 de coup critique ×3 (NBot réagit 💥). Pendant le chrono seulement, chaque
    personne qui réagit au post d'un autre lui donne AURA["reaction"] (une fois par personne et
    par post). Pas de phase de vote après : Nactimel n'en veut pas. À la fin du chrono, NBot
    annonce le podium. Les liens d'images ne comptent pas (seules les pièces jointes passent par
    le filtre -18). Marche seulement NBot allumé.
  • Classement (#🏆・classement-aura, lecture seule, juste sous la battle) : un seul message de
    NBot, le top CLASSEMENT_TOP (5) de l'aura cumulée de la saison (battles, duels et défi du
    jour), avec le nombre de victoires. Toutes les données de NBot sont dans aura.json (à côté du
    script, ou NBOT_DONNEES) : saison, scores, palmarès, anniversaires, défi du jour en cours
    (le format exact est dans charger_classement) ; l'ancien format (juste les scores) est repris
    dans la saison en cours. Écrit d'un coup via un .tmp ; s'il est illisible, il est renommé
    aura.json.illisible, jamais écrasé. Toujours relu juste avant d'être modifié, sans await
    entre la lecture et l'écriture (sinon une écriture en effacerait une autre). Une battle
    compte seulement si au moins 2 joueurs ont marqué (pas de farm en solo). Le message est
    réécrit au lancement (MESSAGES) et après chaque battle ; s'il a été supprimé, NBot en
    reposte un. Il reste visible même NBot éteint.
  • Saisons (SAISONS = True) : une par mois, à l'heure de Paris. Au changement de mois (vérifié
    au démarrage, chaque minute par la veille et après chaque battle ou défi du jour), NBot
    annonce le podium dans #battle-d’aura (ping du podium seulement), l'ajoute au palmarès et
    remet les scores à zéro.
  • Heure : maintenant() donne l'heure de Paris (zoneinfo) pour les saisons, le défi du jour et
    les anniversaires, même sur un serveur en UTC. Sous Windows sans le paquet tzdata, c'est
    l'heure du PC ; l'image Docker installe tzdata.
  • Défi du jour (DEFI_DU_JOUR, demandé par Nactimel en déc. 2026) : chaque jour à
    DEFI_JOUR_HEURE (18 h), NBot clôt le défi d'avant et poste un thème de THEMES_DEFI_JOUR (pas
    un des 10 derniers) dans #battle-d’aura. Une participation = une RÉPONSE (fonction Répondre
    de Discord) à son message, avec une photo ou un GIF en pièce jointe, un GIF du menu
    (SITES_GIF) ou un autocollant : pas de lien d'image (le filtre -18 ne vérifie que les
    pièces jointes). À la clôture, NBot relit l'historique (rien n'est perdu s'il a redémarré) :
    chaque participation vaut le nombre de personnes différentes qui y ont réagi (ni l'auteur,
    ni les bots) ; la meilleure (ex aequo compris) gagne DEFI_JOUR_BONUS aura au classement et
    +1 dans "defis". Annonce avec ping des gagnants seulement. Le défi en cours est dans
    aura.json ("defi_jour"), retiré dès qu'il est compté : jamais compté deux fois. Si NBot
    était éteint à l'heure dite, il rattrape à son retour. Thèmes choisis pour ne jamais
    demander de photo de quelqu'un (pas de selfie).
  • Niveaux (XP, annonces de niveau, rôles « 🌱/🔥/⚡/💎/🌌 Niveau … ») : essayés puis RETIRÉS à
    la demande de Nactimel (déc. 2026), il n'aime pas ce système : ne pas les remettre sans qu'il
    le demande. Si la version avec niveaux a tourné, ses rôles « Niveau … » sont listés « pas dans
    la config » (à supprimer à la main) et une clé "xp" peut rester dans aura.json : ignorée.
  • Carte /aura [membre] : légende, aura et rang de la saison, victoires, défis du jour gagnés,
    palmarès. Visible par tous dans #battle-d’aura, visible seulement
    par celui qui tape la commande ailleurs (pour ne pas encombrer les autres salons).
  • /lfg jeu joueurs [quand] : seulement dans les salons de la section 🎮 GAMING. NBot poste la
    recherche (embed + bouton « Je viens »), sans ping ; quand l'équipe est complète, NBot
    mentionne les joueurs inscrits (ils ont cliqué eux-mêmes). Re-cliquer = se retirer ; le
    créateur ne peut pas se retirer. Le bouton ne marche plus après LFG_DUREE h. Une recherche
    par membre toutes les LFG_ATTENTE s. L'équipe est relue dans l'embed du message (rien n'est
    stocké). Les textes tapés sont limités à 40 caractères et refusés s'ils contiennent un lien,
    une invitation, un site -18 (SITES_18) ou @everyone/@here (texte_refuse).
  • Mot du matin (#☀️・happiness dans DISCUSSIONS, lecture seule, demandé par Nactimel en déc. 2026 ;
    d'abord appelé ☀️・bonjour, nom qu'il n'aimait pas : il est dans "avant", donc renommé) :
    chaque jour à MATIN_HEURE (6 h, Paris), une phrase qui donne de la force ou de la joie
    (PHRASES_MATIN) ou une citation avec son auteur (CITATIONS_MATIN : seulement des citations
    dont l'auteur est sûr, pas les fausses attributions qui circulent). mot_du_jour() ne dépend
    que de la date : toutes passent dans un ordre mélangé avant de revenir. Titre tiré de
    SALUTS_MATIN, façon « Bon courage pour cette journée ! » : Nactimel n'aime pas les titres du
    genre « Bonjour et bon mercredi tout le monde ! » (pas de jour de la semaine). Une fois par
    jour ("matin_fait" dans aura.json) ; rattrapé au redémarrage seulement avant midi.
    Membre du jour (demandé par Nactimel) : sous la phrase, « ✨ @X est incroyable ! »
    (COMPLIMENTS_MATIN), un membre au hasard qui voit le salon, ni bot ni nouveau en attente des
    règles. Tout le monde passe avant que quelqu'un revienne ("matin_tagues" = les ids du tour),
    jamais deux jours de suite le même. Seul lui est mentionnable ; MATIN_SILENCIEUX : aucun
    téléphone ne sonne à 6 h, le tagué voit quand même la pastille rouge.
  • Concours de temps de jeu (#💭・autres-sujets, demandé par Nactimel en déc. 2026, « comme le
    classement de jeu de Discord », sans ping) : chaque minute, compter_temps_de_jeu() ajoute le
    temps écoulé à ceux dont Discord affiche « Joue à … » (PRESENCE INTENT ; trou de plus de
    RELEVE_MAX = NBot éteint, pas compté). D'abord à la semaine, puis À LA JOURNÉE à sa demande
    (« reset à 18h ») : de TEMPS_DE_JEU_HEURE à la même heure le lendemain ("temps_de_jeu" dans
    aura.json) ; à cette heure-là, podium dans SALON_TEMPS_DE_JEU puis remise à zéro. Si
    l'envoi échoue, nouvel essai à la minute suivante. /temps-de-jeu : classement en cours (rien
    que pour soi), et participer:non pour se retirer ("temps_de_jeu_exclus").
  • Anniversaires (#🎂・anniversaires dans DISCUSSIONS, salon demandé par Nactimel) :
    /anniversaire ajouter (jour + mois, JAMAIS l'année : rien sur l'âge) et /anniversaire retirer,
    réponses visibles par le membre seul. Le jour J à ANNIV_HEURE (9 h), NBot souhaite
    l'anniversaire avec un ping de la personne seulement, une fois par jour ("anniversaires_fetes"
    dans aura.json). Né un 29 février : fêté le 28 les autres années. Quelqu'un qui a quitté le
    serveur n'est pas fêté.
  • 🗿 Légende de l'aura : rôle du n°1 de la saison (ex aequo compris). Tant que personne n'a
    marqué dans la nouvelle saison, la légende de la saison d'avant le garde. AUCUN droit,
    placé juste sous les Admins (pour que sa couleur se voie), pas mentionnable, absent des
    questions d'arrivée. Seul NBot le donne : s'il est donné ou retiré à la main, NBot remet en
    ordre aussitôt (on_member_update).
  • Garde des droits (on_guild_role_update) : si les droits d'un rôle de la config ou de
    @everyone changent (les Admins ont « Gérer les rôles »), NBot les remet aussitôt et prévient
    dans #logs. Les permissions des salons, elles, ne sont remises qu'au redémarrage.
    Aucun bot existant ne le faisait (recherche déc. 2026 : « Aura », « Aurix », « Auraxis » =
    points d'aura permanents ou jeu RPG, pas de battle chronométrée).
  • Notifications par défaut du serveur : @mentions seulement (NOTIFICATIONS_PAR_DEFAUT).
  • Historique (#logs) : fait par NBot (HISTORIQUE_NBOT = True) depuis qu'il est hébergé ; Carl-bot
    a été retiré (décision de Nactimel, déc. 2026), et son rôle 📋 Logs n'est plus dans la config
    (listé « pas dans la config », à supprimer à la main). Seuls les admins (et NBot) voient #logs,
    sans pouvoir y écrire ni effacer. Les alertes AutoMod y arrivent aussi. Limite : après un
    redémarrage, NBot ne connaît pas le texte des messages envoyés avant (« contenu inconnu »).
  • Bots tiers : Jockie Music (#musique, commandes m!), MonitoRSS (flux RSS dans les salons de
    notifs), NotifyMe (créateurs suivis dans #notifs-réseaux). Ils ont tous le rôle 🤖 Bots.

Pièges Discord déjà rencontrés
  • L'ancien système (✅/❌ sous les règles, rôles par réactions dans #🎭・rôles, expulsion par ❌)
    a été abandonné : il ne marchait que bot allumé, et le bot n'est pas hébergé. Le script
    retire les anciennes réactions des messages du bot ; #🎭・rôles est à supprimer à la main.
  • Ne pas utiliser max_ratelimit_timeout de discord.py : la création de rôles a une fenêtre de
    48 h (environ 250 rôles) et discord.py bloquait à tort dès le 2e rôle.
  • Un salon ne peut être renommé que 2 fois en 10 min : ne jamais renommer en boucle.
    Discord écrit les salons écrits en minuscules avec des tirets, d'où meme_nom().
  • Pas d'espace possible dans le nom d'un salon écrit (Discord met « - »).
  • Intents privilégiés demandés (SERVER MEMBERS + MESSAGE CONTENT), à activer dans le
    Developer Portal, sinon discord.PrivilegedIntentsRequired. PRESENCE en plus pour le temps
    de jeu : s'il n'est pas activé, demarrer() se reconnecte sans (le reste marche).
  • Après un déplacement de salon, on attend PAUSE : le cache de discord.py doit voir le
    nouvel ordre avant le déplacement suivant.
  • Un seul exemplaire du bot à la fois, sinon tout est fait en double.
  • Commandes slash : si la synchro échoue (Missing Access), NBot a été invité sans le scope
    « applications.commands » : le réinviter avec « bot » + « applications.commands » (OAuth2 →
    URL Generator). Elles sont synchronisées sur le serveur seulement (instantané).
  • discord.ui.View : à créer dans une fonction async seulement (discord.py en a besoin pour sa
    boucle), jamais au chargement du script. Pour que le bouton « Je viens » marche encore après
    un redémarrage : custom_id fixe ("nbot:lfg"), timeout=None et client.add_view au démarrage.
  • AutoMod ne vérifie pas les messages des bots : tout texte tapé dans une commande et reposté
    par NBot doit passer par texte_refuse et rester court.
  • Quand NBot corrige un rôle, Discord renvoie un on_member_update : pas de boucle, car tout est
    comparé avant d'agir.
  • Docker : Python y est le processus n°1 et ne réagit pas au SIGTERM de « docker stop » ; le
    Dockerfile met donc STOPSIGNAL SIGINT (comme Ctrl+C), pour que NBot se déconnecte proprement.
  • Discord peut donner la même position à plusieurs rôles et les départage alors par ancienneté
    (le plus ancien au-dessus) : ordonner_roles compare donc l'ordre affiché (tri de discord.py)
    et renumérote les rôles sous celui du bot ; s'il manque de place, il demande au propriétaire
    de glisser le rôle du bot tout en haut (le bot ne peut pas monter son propre rôle).
  • Deux salons du même type ne doivent jamais avoir la même cle(), même dans des catégories
    différentes : chercher() pourrait prendre celui d'une autre catégorie et l'y déplacer.
  • Les questions d'arrivée sont envoyées en 3 versions de secours (sans les vocaux, puis sans
    les salons dans les réponses) au cas où Discord refuserait la première.
  • Le menu GIF de Discord envoie un lien, pas un fichier. Depuis l'été 2026 (fermeture de
    l'API de Tenor par Google), ce sont des liens Klipy : un GIF du menu rapportait 0 tant que
    klipy.com n'était pas dans SITES_GIF (signalé en battle, déc. 2026). lien_gif() vérifie le
    vrai nom du site, pas juste ces lettres quelque part dans le lien.
  • Pas d'apostrophe droite ' dans le nom d'un salon écrit (Discord la refuse) ; l'apostrophe
    typographique ’ passe, d'où « battle-d’aura ». Si Discord la retirait quand même, le script
    le dit à la création : mettre alors dans la config le nom donné par Discord.
  • discord.Client n'accepte qu'une fonction par événement (la dernière @client.event gagne) :
    on_message gère à la fois les propositions et les battles, ne pas en créer un deuxième
    (pareil pour on_member_update : historique et légende).

Avant de livrer une modification
  • Partir de l'état ACTUEL du serveur (déjà déployé) : la nouvelle version doit le faire
    évoluer sans rien recréer ni perdre (utiliser "avant" pour les renommages).
  • Vérifier au moins la syntaxe : py -m py_compile setup_serveur.py
  • Lancer les tests hors ligne (faux discord.py, aucun réseau, n'écrivent jamais à côté du
    script) : py -I tests/test_nbot.py. Les compléter quand on ajoute ou change une fonction.
  • Ne jamais demander le token dans la conversation ni l'écrire dans le fichier.
"""

import asyncio
import calendar
import datetime
import json
import logging
import math
import os
import random
import re
import sys
import traceback
import unicodedata
from time import monotonic
from typing import Optional
from urllib.parse import urlsplit

try:
    import discord
except ImportError:
    sys.exit("Il manque discord.py, installe-le avec :  pip install -U discord.py")


# ═════════════════════════════════════════════════════════════════════════
#  CONFIG — c'est ici que tu modifies ton serveur
# ═════════════════════════════════════════════════════════════════════════

NOM_SERVEUR = "Nactimel's Server🥛"

# Plan B : le bot n'a pas besoin de rester allumé, il configure puis s'arrête.
# Mets True pour jouer aux battles d'aura : NBot reste alors en ligne tant que la fenêtre est
# ouverte (il met aussi 👍 / 👎 sous les propositions). Ctrl+C ou fermer la fenêtre l'arrête.
# Hébergé avec Docker, NBot reste toujours en ligne, quoi que dise cette ligne.
RESTER_EN_LIGNE = False
# Historique dans #logs (messages supprimés ou modifiés, arrivées, départs, sanctions…), tenu
# par NBot quand il est en ligne. Il remplace Carl-bot.
HISTORIQUE_NBOT = True

ROLE_NACTIMEL = "👑 Nactimel"  # toi : tous les droits
ROLE_ADMINS = "🛡️ Admins"     # tes amis de confiance : de quoi gérer un problème, pas de quoi tout casser
ROLE_GAMING = "🎮 Gaming"
ROLE_TECH = "💻 Tech"
ROLE_VISIONNAGE = "📺 Visionnage"
ROLE_BOTS = "🤖 Bots"      # à donner aux bots que tu ajoutes (musique, notifs…)
ROLE_LEGENDE = "🗿 Légende de l'aura"  # donné par NBot au n°1 du classement d'aura, et à personne d'autre
ROLE_MEMBRE = "🥛 Membre"  # donné par Discord à l'arrivée (réponse à la question d'arrivée)

# ── Droits ──
# Tout ce qui n'est pas écrit dans ces listes est interdit, et elles sont remises comme ici à
# chaque lancement (même si quelqu'un a changé quelque chose à la main dans Discord).
# Quels salons chacun voit, ce n'est pas ici : ce sont les catégories plus bas.

# Tout le monde. Un nouveau ne peut quand même rien poster (ni message, ni réaction, ni image)
# tant qu'il n'a pas accepté les règles : c'est le Rules Screening de Discord qui bloque.
# Pas de fils, d'invitations, de changement de pseudo, de sondages, de soundboard, d'autocollants
# d'autres serveurs, de @everyone / @here…
DROITS_TOUT_LE_MONDE = discord.Permissions(
    view_channel=True, read_message_history=True,         # voir les salons et lire les anciens messages
    send_messages=True, send_messages_in_threads=True,    # écrire (aussi dans un fil, si toi tu en crées un)
    add_reactions=True,                                   # réagir
    use_external_emojis=True,                             # emojis d'autres serveurs (pour ceux qui ont Nitro)
    attach_files=True,                                    # images et fichiers (le -18 est bloqué par Discord)
    embed_links=True,                                     # aperçus des liens et GIF
    use_application_commands=True,                        # commandes des bots (ex : le bot musique)
    connect=True, speak=True, use_voice_activation=True,  # venir et parler en vocal
    stream=True,                                          # caméra et partage d'écran (watch party)
)

# En plus, pour les 🛡️ Admins : de quoi régler un problème et changer les rôles de quelqu'un, mais
# pas de gestion des salons ni des réglages du serveur (ils ne peuvent pas supprimer le serveur).
DROITS_ADMINS = discord.Permissions(
    manage_roles=True,  # donner / retirer Gaming, Tech, Visionnage… (seulement les rôles sous le leur ;
                        # ça permet aussi de les modifier : le script remet tout à chaque lancement)
    kick_members=True, ban_members=True, moderate_members=True,  # expulser, bannir, exclure un moment
    manage_messages=True, manage_threads=True,                    # supprimer ou épingler des messages
    mute_members=True, deafen_members=True, move_members=True,    # gérer les vocaux
    manage_nicknames=True, view_audit_log=True, mention_everyone=True,
    create_instant_invite=True, change_nickname=True,             # inviter des gens, changer de pseudo
    attach_files=True, embed_links=True, stream=True,             # comme un membre
    use_external_emojis=True, use_external_stickers=True,         # emojis et autocollants d'autres serveurs
)

# En plus, pour les bots que tu ajoutes (rôle 🤖 Bots) : ce qu'il leur faut pour leurs messages.
DROITS_BOTS = discord.Permissions(attach_files=True, embed_links=True, use_external_emojis=True)

# Rôles, du plus haut au plus bas. C'est aussi la hiérarchie (un rôle n'agit que sur ceux
# d'en dessous) et l'ordre d'affichage dans la liste de droite.
#   couleur      : code couleur 0xRRGGBB
#   a_part       : membres affichés à part dans la liste de droite
#   mentionnable : tout le monde peut le @mentionner. Gaming, Tech, Visionnage : NON (un membre a
#                  pingé tout @Gaming pour sa pub) ; Admins et Nactimel peuvent quand même les pinger
#   droits       : ce que le rôle permet en plus de DROITS_TOUT_LE_MONDE, remis comme ici à
#                  chaque lancement (Gaming, Tech, Visionnage : rien, ils ouvrent juste leur section)
#   avant        : anciens noms → le rôle est renommé au lieu d'en créer un nouveau
ROLES = [
    {"nom": ROLE_NACTIMEL,   "couleur": 0xF1C40F, "a_part": True, "mentionnable": False,
     "droits": discord.Permissions(administrator=True)},
    {"nom": ROLE_ADMINS,     "couleur": 0xE74C3C, "a_part": True, "mentionnable": True,
     "droits": DROITS_ADMINS, "avant": ["👑 Admin"]},
    # Juste sous les Admins pour que sa couleur se voie, mais AUCUN droit : il n'ouvre rien et ne
    # permet rien (NBot remet ses droits à zéro aussitôt si quelqu'un les change).
    {"nom": ROLE_LEGENDE,    "couleur": 0x1ABC9C, "a_part": True, "mentionnable": False,
     "droits": discord.Permissions.none()},
    {"nom": ROLE_GAMING,     "couleur": 0x9B59B6, "a_part": True, "mentionnable": False,
     "droits": discord.Permissions.none()},
    {"nom": ROLE_TECH,       "couleur": 0x3498DB, "a_part": True, "mentionnable": False,
     "droits": discord.Permissions.none()},
    {"nom": ROLE_VISIONNAGE, "couleur": 0xE91E63, "a_part": True, "mentionnable": False,
     "droits": discord.Permissions.none(), "avant": ["🍿 Otaku & Cinéphile"]},
    {"nom": ROLE_BOTS,       "couleur": 0x95A5A6, "a_part": True, "mentionnable": False,
     "droits": DROITS_BOTS},
    {"nom": ROLE_MEMBRE,     "couleur": 0xF5E6C8, "a_part": True, "mentionnable": False,
     "droits": discord.Permissions.none()},
]



def texte(nom, sujet=None, lecture_seule=False, prive=None, avant=()):
    """Salon écrit.
    lecture_seule=True : les membres lisent (et réagissent), seuls les Admins et les Bots écrivent.
    prive=[rôles]      : seuls ces rôles voient ce salon, même dans une catégorie ouverte."""
    return {"type": "texte", "nom": nom, "sujet": sujet, "lecture_seule": lecture_seule,
            "prive": prive, "avant": list(avant)}


def vocal(nom, limite=0, prive=None, avant=()):
    """Salon vocal. limite : nombre max de personnes (0 = illimité). prive : comme pour texte()."""
    return {"type": "vocal", "nom": nom, "limite": limite, "prive": prive, "avant": list(avant)}


SALON_BIENVENUE = "👋・bienvenue"
SALON_REGLES = "📜・règles"
SALON_ARRIVEES = "💬・nouveaux-arrivants"  # Discord y annonce aussi les arrivées
SALON_GENERAL = "💬・général"
SALON_MATIN = "☀️・happiness"
SALON_AUTRES_SUJETS = "💭・autres-sujets"
SALON_PROPOSITIONS = "💡・propositions"
SALON_BATTLE = "✨・battle-d’aura"  # apostrophe typographique ’ : Discord refuse l'apostrophe droite '
SALON_CLASSEMENT = "🏆・classement-aura"
SALON_ANNIVERSAIRES = "🎂・anniversaires"
SALON_ADMIN = "🔒・admin"
SALON_LOGS = "📋・logs"
CATEGORIE_GAMING = "🎮 GAMING"  # /lfg (chercher des joueurs) marche dans ses salons

# Catégories et salons, dans l'ordre d'affichage.
#   "prive": [rôles] → seuls ces rôles voient la catégorie.
#   Les admins voient toujours tout (ajoutés automatiquement), et toi aussi en tant que proprio.
#   ROLE_BOTS est dans les sections où les bots doivent pouvoir poster ou venir en vocal.
#   Deux salons écrits (ou deux vocaux) ne doivent jamais avoir les mêmes lettres, même dans des
#   catégories différentes : le script les confondrait. D'où « admin-gaming », « recommandations-tech »…
CATEGORIES = [
    {"nom": "🥛 ACCUEIL", "salons": [  # ouverte à tous
        texte(SALON_BIENVENUE, "Bienvenue sur Nactimel's Server 🥛", lecture_seule=True),
        texte(SALON_REGLES, "Les règles du serveur, acceptées en arrivant", lecture_seule=True),
        texte("📢・annonces", "Les annonces des admins", lecture_seule=True),
        texte(SALON_ARRIVEES, "Dis bonjour et pose tes questions", avant=["💬・général-accueil"]),
        vocal("👋 Accueil"),
        texte("🔒・admin-accueil", "Réservé aux admins", prive=[ROLE_ADMINS]),
        vocal("🔒 Admin Accueil", prive=[ROLE_ADMINS]),
    ]},
    {"nom": "💬 DISCUSSIONS", "salons": [  # ouverte à tous (les questions d'arrivée l'exigent)
        texte(SALON_GENERAL, "Pour parler de tout et de rien"),
        texte(SALON_MATIN, "Chaque matin à 6 h : une phrase pour bien commencer la journée, et un membre "
                           "à l'honneur ☀️",
              lecture_seule=True, avant=["☀️・bonjour"]),
        texte("📸・médias", "Images, vidéos, memes…"),
        texte("📱・réseaux-sociaux", "TikTok, Insta, YouTube, Twitch…"),
        texte(SALON_AUTRES_SUJETS, "Tout ce qui ne rentre pas ailleurs · chaque jour, le podium du temps de jeu 🎮"),
        texte(SALON_BATTLE, "Tape /battle pour défier quelqu'un en duel d'aura ou lancer une battle avec tout "
                            "le salon · /aura pour voir ta carte · un défi du jour chaque jour"),
        texte(SALON_CLASSEMENT, "Le podium des joueurs qui ont le plus d'aura (battles, duels et défi du jour)",
              lecture_seule=True),
        texte(SALON_PROPOSITIONS, "Tes idées pour le serveur, votez avec 👍 / 👎"),
        texte(SALON_ANNIVERSAIRES, "Enregistre ton anniversaire avec /anniversaire : NBot te le souhaitera ici 🎂"),
        vocal("🏠 QG", avant=["🛋️ Chill"]),
        texte("🔒・admin-discussions", "Réservé aux admins", prive=[ROLE_ADMINS]),
        vocal("🔒 Admin Discussions", prive=[ROLE_ADMINS]),
    ]},
    {"nom": CATEGORIE_GAMING, "prive": [ROLE_GAMING, ROLE_BOTS], "salons": [
        texte("⚔️・league-of-legends", "Games, builds, ranked… /lfg pour trouver des joueurs"),
        texte("🕹️・autres-jeux", "Tous les autres jeux · /lfg pour trouver des joueurs"),
        texte("🎥・replays", "Vos replays et vos plus belles actions"),
        texte("⭐・recommandations-gaming", "Un jeu à faire découvrir ? Partage tes coups de cœur"),
        vocal("⚔️ League of Legends"),
        vocal("🎮 Gaming"),
        vocal("🎮 Gaming 2"),
        texte("🔒・admin-gaming", "Réservé aux admins", prive=[ROLE_ADMINS]),
        vocal("🔒 Admin Gaming", prive=[ROLE_ADMINS]),
    ]},
    {"nom": "💻 TECH", "prive": [ROLE_TECH, ROLE_BOTS], "salons": [
        texte("💻・tech", "PC, téléphones, dev, actus…"),
        texte("🛠️・entraide", "Un bug, un PC qui rame, un conseil d'achat ? C'est ici"),
        texte("🖥️・setups", "Présente ton setup : PC, téléphone, gadgets…"),
        texte("⭐・recommandations-tech", "Applis, matos, gadgets… tes coups de cœur tech"),
        texte("💻・notifs-tech", "Actus tech", lecture_seule=True),
        vocal("💻 Tech Talk"),
        vocal("🛠️ Support Tech"),
        texte("🔒・admin-tech", "Réservé aux admins", prive=[ROLE_ADMINS]),
        vocal("🔒 Admin Tech", prive=[ROLE_ADMINS]),
    ]},
    {"nom": "📺 VISIONNAGE", "prive": [ROLE_VISIONNAGE, ROLE_BOTS], "avant": ["🍿 CHILL"], "salons": [
        texte("🎌・anime-manga", "Tes animes et mangas du moment"),
        texte("🎬・films-séries", "Films et séries : avis, recos, débats"),
        texte("⭐・recommandations-visionnage", "Animes, mangas, films et séries à ne pas rater"),
        texte("📺・notifs-anime-film", "Sorties animes, mangas, films et séries", lecture_seule=True),
        vocal("🍿 Watch party"),
        texte("🔒・admin-visionnage", "Réservé aux admins", prive=[ROLE_ADMINS]),
        vocal("🔒 Admin Visionnage", prive=[ROLE_ADMINS]),
    ]},
    {"nom": "🤖 BOTS", "salons": [  # ouverte à tous
        texte("🎵・musique", "Les commandes du bot musique, c'est ici"),
        texte("📱・notifs-réseaux", "Nouveaux posts et lives", lecture_seule=True),
    ]},
    {"nom": "🔒 ADMIN", "prive": [ROLE_ADMINS], "salons": [
        texte(SALON_ADMIN, "Réservé aux admins"),
        texte(SALON_LOGS, "Historique : messages supprimés ou modifiés, arrivées, départs, sanctions…"),
        vocal("🔒 Admin"),
    ]},
]

# Question posée par Discord à chaque nouveau, à son arrivée (on y répond pour entrer). Tout le
# monde peut changer ses réponses plus tard dans « Salons et rôles », en haut de la liste des salons.
# Chaque réponse donne ses rôles et ajoute les salons de sa section à la liste du membre.
# C'est le script qui la gère : modifie-la ici plutôt que dans Discord.
QUESTION_ARRIVEE = {
    "titre": "Qu'est-ce qui t'intéresse ? (plusieurs choix possibles)",
    "obligatoire": True,
    "choix": [
        # (emoji, titre, description, rôles donnés)
        ("🎮", "Gaming", "LoL, autres jeux, replays et vocal gaming", [ROLE_GAMING, ROLE_MEMBRE]),
        ("💻", "Tech", "PC, setups, entraide et support tech", [ROLE_TECH, ROLE_MEMBRE]),
        ("📺", "Visionnage", "Animes, mangas, films, séries et watch party", [ROLE_VISIONNAGE, ROLE_MEMBRE]),
        ("💬", "Juste discuter", "Pas de section en plus, juste papoter", [ROLE_MEMBRE]),
    ],
}

# Les règles : affichées dans #règles, et à recopier une fois dans Discord pour que chaque
# nouveau doive les accepter avant de pouvoir parler (le script le rappelle à la fin).
REGLES = [
    "Respect et bonne ambiance avec tout le monde.",
    "Pas de spam, ni de pub sans l'accord d'un admin.",
    "Pas de contenu choquant ni -18, images comprises.",
    "Chaque sujet dans son salon (le reste va dans #💬・général).",
    "Pas de spoil sans balise ||spoiler|| : animes, mangas, films, séries, tout !",
    "Un souci ? Ping un admin. Les admins ont le dernier mot.",
]

# ── Battle d'aura ── (dans #✨・battle-d’aura, seulement quand NBot est en ligne)
#   /battle                : Discord propose les adversaires et la durée pendant qu'on tape.
#                            Avec un adversaire (jusqu'à 3) : duel, qui commence quand il clique sur
#                            ⚔️. Sans adversaire : battle ouverte à tout le salon.
#   « !battle @pseudo 30 » : la même chose, en tapant (« !battle 30 » pour tout le salon).
# Pendant le chrono, les joueurs spamment leurs émotes, GIF, photos et autocollants qui ont le
# plus d'aura, et tout le monde peut réagir à leurs posts pour leur en donner. À la fin du
# chrono, NBot annonce le gagnant.
BATTLE_DUREE = 60  # secondes de chrono si on n'en donne pas (entre 15 et 300)
DEFI_ATTENTE = 60  # secondes pour accepter un défi en cliquant sur ⚔️, sinon il est annulé
EMOTES_MAX = 10    # émotes comptées au maximum par message
# Classement dans #🏆・classement-aura : l'aura de toutes les battles s'additionne (il faut au
# moins 2 joueurs qui marquent pour que ça compte). Le n°1 reçoit le rôle 🗿 Légende de l'aura.
# Les points sont gardés dans le fichier aura.json : ne le supprime pas.
CLASSEMENT_TOP = 5  # nombre de joueurs affichés
SAISONS = True      # le 1er de chaque mois : podium annoncé, gardé dans le palmarès, classement à zéro
AURA = {           # aura rapportée par…
    "photo": 15,        # chaque photo envoyée
    "gif": 15,          # chaque GIF (fichier, ou pris dans le menu GIF de Discord)
    "autocollant": 10,  # chaque autocollant
    "emote": 2,         # chaque émote (EMOTES_MAX au maximum par message)
    "reaction": 5,      # chaque personne qui réagit à ton post pendant le chrono (pas toi-même)
}

# ── Défi du jour ── (dans #✨・battle-d’aura, NBot en ligne ; heures de Paris)
# Chaque jour à DEFI_JOUR_HEURE, NBot propose un thème : on répond à son message avec une photo, un
# GIF ou un autocollant, et tout le monde réagit aux réponses qu'il préfère. Le lendemain à la même
# heure, la réponse qui a des réactions du plus de personnes différentes (sans compter son auteur)
# gagne DEFI_JOUR_BONUS aura au classement, puis un nouveau défi commence.
DEFI_DU_JOUR = True
DEFI_JOUR_HEURE = 18
DEFI_JOUR_BONUS = 50
THEMES_DEFI_JOUR = [  # tirés au hasard, sans reprendre un des 10 derniers
    "le GIF de chat qui a le plus d'aura 🐱",
    "le GIF de chien qui a le plus d'aura 🐶",
    "le meme qui résume ta semaine",
    "ta plus belle capture d'écran de jeu",
    "le GIF d'anime le plus stylé",
    "le GIF de film ou de série qui a le plus d'aura",
    "le meme gaming le plus drôle",
    "ta réaction quand le Wi-Fi coupe en pleine game (GIF)",
    "l'autocollant le plus chaotique",
    "la plus belle photo de paysage ou de ciel que tu as prise",
    "la photo de ton repas du jour",
    "ton fond d'écran actuel",
    "ton setup ou ton coin gaming",
    "la photo de ton animal (ou d'un animal qui a de l'aura)",
    "le GIF qui représente ton humeur du jour",
    "le GIF de sport le plus incroyable",
    "le GIF de danse le plus improbable",
    "le meme le plus nul… mais drôle",
]

# ── Chercher des joueurs ── (/lfg dans les salons de la section 🎮 GAMING, NBot en ligne)
# « /lfg LoL 2 » : NBot poste la recherche avec un bouton « Je viens ». Personne n'est pingé, sauf
# l'équipe quand elle est complète.
LFG_DUREE = 3      # heures pendant lesquelles on peut cliquer sur « Je viens »
LFG_ATTENTE = 120  # secondes entre deux recherches d'un même membre (anti-spam)

# ── Anniversaires ── (dans #🎂・anniversaires, NBot en ligne)
# Chacun enregistre son jour et son mois avec /anniversaire (jamais l'année). Ce jour-là, à
# ANNIV_HEURE (heure de Paris), NBot lui souhaite avec un ping.
ANNIV_HEURE = 9

# ── Mot du matin ── (dans #☀️・happiness, NBot en ligne ; heure de Paris)
# Chaque jour à MATIN_HEURE, NBot poste une phrase qui donne de la force ou de la joie, ou une
# citation avec son auteur. Une différente chaque jour : toutes passent avant qu'une revienne.
# Si NBot était éteint à 6 h, il la poste à son retour, mais seulement avant midi.
MOT_DU_MATIN = True
MATIN_HEURE = 6
SALUTS_MATIN = [  # le titre du message, un différent chaque jour (pas le jour de la semaine)
    "Bon courage pour cette journée !",
    "Plein de courage pour aujourd'hui !",
    "Force à vous pour cette journée !",
    "Bonne journée et bon courage à tous !",
    "Belle journée à vous, et bon courage !",
]
PHRASES_MATIN = [  # phrases sans auteur (écrites pour le serveur)
    "Nouvelle journée, nouvelle chance. Vas-y doucement, mais vas-y.",
    "Tu n'as pas besoin d'être parfait aujourd'hui, juste un peu meilleur qu'hier.",
    "Le café n'est pas encore prêt, mais ton aura, elle, est déjà là. 🗿",
    "Chaque petit pas compte, même ceux que personne ne voit.",
    "Si hier était dur, aujourd'hui est une page blanche. Écris quelque chose de bien.",
    "Souris : ça ne coûte rien et ça fait gagner +10 aura.",
    "Tu es plus fort que tu ne le crois, et plus entouré que tu ne le penses.",
    "Pas besoin de tout réussir aujourd'hui. Fais juste ton max, le reste suivra.",
    "Bois de l'eau, prends l'air, et n'oublie pas que tu gères.",
    "Aujourd'hui, sois la raison pour laquelle quelqu'un sourit.",
    "Les journées difficiles fabriquent les gens solides.",
    "Ton rythme est le bon. Ne te compare qu'à toi-même.",
    "Un pas après l'autre, et même les montagnes deviennent des collines.",
    "Rappel du jour : tu as déjà survécu à 100 % de tes mauvais jours.",
    "Fais aujourd'hui ce que ton toi de demain te remerciera d'avoir fait.",
    "Un message à un pote, un compliment, un merci : les petites choses font les grandes journées.",
    "La motivation va et vient, mais l'habitude reste.",
    "Même les étoiles ont besoin de nuit pour briller. Ton moment arrive.",
    "Prends une grande inspiration. C'est parti, tu vas assurer.",
    "Le serveur entier croit en toi aujourd'hui. Oui, toi. 🥛",
    "Tu as le droit d'être fatigué. Repose-toi s'il le faut, mais n'abandonne pas.",
    "Les meilleurs moments de la journée sont ceux qu'on partage. Passe dire bonjour !",
    "Aujourd'hui, essaie quelque chose de nouveau, même tout petit.",
    "Personne n'a ta façon de voir le monde. C'est ta force.",
    "Contrôle ce que tu peux, lâche prise sur le reste, et avance.",
    "Ce n'est pas grave d'aller lentement, tant que tu n'arrêtes pas.",
    "Le travail d'aujourd'hui, c'est l'aura de demain.",
    "Sois gentil avec les autres, et surtout avec toi-même.",
    "Quelqu'un, quelque part, est content que tu existes.",
    "Lève-toi, étire-toi, et va chercher ce qui est à toi.",
]
CITATIONS_MATIN = [  # (citation, auteur ou origine) : seulement des citations dont l'auteur est sûr
    ("Petit à petit, l'oiseau fait son nid.", "proverbe français"),
    ("Après la pluie, le beau temps.", "proverbe français"),
    ("Qui ne tente rien n'a rien.", "proverbe français"),
    ("L'union fait la force.", "proverbe"),
    ("Tombe sept fois, relève-toi huit.", "proverbe japonais"),
    ("Seul on va plus vite, ensemble on va plus loin.", "proverbe africain"),
    ("Le meilleur moment pour planter un arbre, c'était il y a vingt ans. Le deuxième meilleur moment, "
     "c'est maintenant.", "proverbe chinois"),
    ("Rien ne sert de courir ; il faut partir à point.", "Jean de La Fontaine"),
    ("Aide-toi, le Ciel t'aidera.", "Jean de La Fontaine"),
    ("Patience et longueur de temps font plus que force ni que rage.", "Jean de La Fontaine"),
    ("On a souvent besoin d'un plus petit que soi.", "Jean de La Fontaine"),
    ("Aux âmes bien nées, la valeur n'attend point le nombre des années.", "Pierre Corneille"),
    ("Hâtez-vous lentement, et, sans perdre courage, vingt fois sur le métier remettez votre ouvrage.",
     "Nicolas Boileau"),
    ("Il faut cultiver notre jardin.", "Voltaire"),
    ("Ce n'est pas parce que les choses sont difficiles que nous n'osons pas, c'est parce que nous "
     "n'osons pas qu'elles sont difficiles.", "Sénèque"),
    ("Un voyage de mille lieues commence par un premier pas.", "Lao Tseu"),
    ("Au milieu de l'hiver, j'apprenais enfin qu'il y avait en moi un été invincible.", "Albert Camus"),
    ("On ne voit bien qu'avec le cœur. L'essentiel est invisible pour les yeux.", "Antoine de Saint-Exupéry"),
    ("Il n'y a qu'un bonheur dans la vie, c'est d'aimer et d'être aimé.", "George Sand"),
    ("Ce qui ne me tue pas me rend plus fort.", "Friedrich Nietzsche"),
]
# Le membre du jour : sous la phrase, NBot tague un membre au hasard (« @X est incroyable ! »).
# Seulement quelqu'un qui voit le salon (pas un bot, ni un nouveau qui n'a pas accepté les règles) ;
# tout le monde passe avant que quelqu'un revienne, et jamais deux jours de suite la même personne.
MEMBRE_DU_JOUR = True
MATIN_SILENCIEUX = True  # aucun téléphone ne sonne à 6 h ; le membre tagué voit quand même la pastille rouge
COMPLIMENTS_MATIN = [  # {membre} = le membre tagué ce jour-là
    "{membre} est incroyable !",
    "{membre} est une personne formidable !",
    "{membre} est une personne en or !",
    "{membre} rend ce serveur meilleur !",
    "{membre}, tu es incroyable, ne l'oublie pas !",
    "{membre} a une aura de folie aujourd'hui ! 🗿",
]

# ── Concours de temps de jeu ── (NBot en ligne ; heure de Paris)
# NBot compte le temps que chacun passe sur des jeux (ce que Discord affiche « Joue à … »).
# Chaque jour à TEMPS_DE_JEU_HEURE, il annonce le podium des dernières 24 h dans
# SALON_TEMPS_DE_JEU, sans ping, et le compteur repart à zéro. /temps-de-jeu montre le
# classement en cours (et permet de se retirer du concours). Il faut activer PRESENCE INTENT
# dans le Developer Portal ; sinon NBot démarre quand même, sans le concours.
TEMPS_DE_JEU = True
SALON_TEMPS_DE_JEU = SALON_AUTRES_SUJETS
TEMPS_DE_JEU_HEURE = 18  # chaque jour à cette heure : podium, puis remise à zéro
TEMPS_DE_JEU_PODIUM = 5  # combien de joueurs dans l'annonce

# ── Sécurité ──
# Toujours appliqué : le filtre de Discord qui bloque les images -18 est mis sur « tous les
# membres », et aucun salon ne peut être marqué 18+ (ces salons-là échappent au filtre).
AUTOMOD = True           # filtres de Discord (spam, pub, contenu sexuel, liens -18), actifs même bot éteint
COMPTE_RECENT_JOURS = 7  # dans #logs, ⚠️ si un compte qui rejoint a moins de 7 jours

# Notifications par défaut du serveur : @mentions seulement. Ça vaut pour tous ceux qui n'ont
# pas réglé leurs notifications eux-mêmes ; chacun peut toujours changer pour lui.
# (discord.NotificationLevel.all_messages = tous les messages)
NOTIFICATIONS_PAR_DEFAUT = discord.NotificationLevel.only_mentions

# Mode Communauté de Discord (déjà activé sur ton serveur) : salon de règles officiel,
# e-mail vérifié obligatoire pour parler et analyse des images envoyées.
MODE_COMMUNAUTE = True
SALON_INFOS_DISCORD = SALON_ADMIN  # où Discord envoie ses infos destinées aux admins

# Messages postés par le bot, et mis à jour si tu changes le texte.
# Écrire « #nom » avec le nom exact d'un salon de la config en fait un lien cliquable.
MESSAGES = {
    SALON_BIENVENUE: """
**Bienvenue sur Nactimel's Server 🥛 !**

En arrivant, tu as accepté les règles (elles sont dans #📜・règles) et choisi ce qui t'intéresse : chaque choix ouvre sa section 🎮 Gaming, 💻 Tech ou 📺 Visionnage.

🔄 Pour changer de section, demande à un admin.
👀 Un salon te manque ? Clique sur le nom du serveur et coche « Afficher tous les salons ».
👋 Viens dire bonjour dans #💬・nouveaux-arrivants ou en vocal dans 👋 Accueil !
🗿 Montre ton aura dans #✨・battle-d’aura : /battle, le défi du jour, et /aura pour voir ta carte.
🎂 Enregistre ton anniversaire avec /anniversaire : NBot te le souhaitera !
🎮 Chaque jour, concours de temps de jeu : /temps-de-jeu pour voir qui a le plus joué.
""",
    SALON_REGLES: ("**📜 Règles du serveur**\n\n" + "\n".join(f"{i}. {r}" for i, r in enumerate(REGLES, 1))
                   + "\n\n✅ Tu les as acceptées en rejoignant le serveur : sans ça, impossible d'écrire."),
}


# ═════════════════════════════════════════════════════════════════════════
#  LE SCRIPT — normalement pas besoin de toucher en dessous
# ═════════════════════════════════════════════════════════════════════════

# Dans Docker, le Dockerfile met NBOT_TOUJOURS_EN_LIGNE=1 : sur un serveur, NBot ne s'arrête jamais
# (s'il s'arrêtait, Docker le relancerait en boucle et la config serait réappliquée sans fin).
HEBERGE = os.getenv("NBOT_TOUJOURS_EN_LIGNE") == "1"
if HEBERGE:
    RESTER_EN_LIGNE = True
# Où garder aura.json : à côté du script, ou dans NBOT_DONNEES (le volume Docker /data, qui
# survit aux mises à jour du conteneur).
DOSSIER_DONNEES = os.getenv("NBOT_DONNEES") or os.path.dirname(os.path.abspath(__file__))

# Heure de Paris pour le défi du jour, les anniversaires et les saisons, même sur un serveur
# réglé en UTC. Sous Windows, le fuseau demande le paquet tzdata : sans lui, on prend l'heure
# du PC (celle de la France, de toute façon).
try:
    from zoneinfo import ZoneInfo
    FUSEAU = ZoneInfo("Europe/Paris")
except Exception:
    FUSEAU = None


def maintenant():
    return datetime.datetime.now(FUSEAU)

intents = discord.Intents.default()
intents.members = True          # arrivées, départs, rôles (à activer dans le Developer Portal)
intents.message_content = True  # contenu des messages supprimés ou modifiés (idem)
intents.presences = TEMPS_DE_JEU  # « Joue à … », pour le concours (idem ; s'il manque, NBot démarre sans)
# Si Discord demande d'attendre (limites anti-spam), discord.py patiente tout seul.
client = discord.Client(intents=intents, max_messages=5000)
PAUSE = 1  # secondes laissées à Discord après un déplacement, pour garder le bon ordre

LIBELLES = {"name": "nom", "category": "catégorie", "overwrites": "permissions", "topic": "sujet",
            "user_limit": "limite", "colour": "couleur", "hoist": "affichage", "mentionable": "mention",
            "permissions": "droits", "nsfw": "18+ retiré"}

# Sites -18 dont les liens sont bloqués par AutoMod (n'importe où dans le message).
SITES_18 = ["pornhub", "xvideos", "xnxx", "xhamster", "redtube", "youporn", "onlyfans", "rule34", "nhentai"]


class Etat:
    """Ce que le gardien retient une fois la configuration faite."""
    def __init__(self):
        self.lance = False
        self.pret = False
        self.guild = None
        self.roles = {}
        self.salons = {}
        self.msg_classement = None  # le message de #🏆・classement-aura, modifié après chaque battle
        self.veille = None          # la tâche de fond (saison, défi, anniversaires, matin)
        self.defi_lance = None           # date du dernier défi du jour posté (évite un doublon)
        self.anniversaires_faits = None  # date des derniers anniversaires souhaités (idem)
        self.matin_fait = None           # date du dernier mot du matin (idem)
        self.releve_jeux = None          # heure du dernier relevé du temps de jeu


etat = Etat()


def cle(nom):
    """Lettres et chiffres du nom, sans accents ni majuscules : sert à reconnaître un salon ou un rôle."""
    return "".join(c for c in unicodedata.normalize("NFKD", nom.lower()) if c.isalnum()) or nom


def meme_nom(a, b):
    """Discord écrit les salons textuels en minuscules avec des tirets : on compare de la même façon."""
    def norme(n):
        return n.strip().lower().replace(" ", "-").replace("\ufe0f", "")
    return norme(a) == norme(b)


def chercher(elements, cfg, deja_pris, categorie_id=None):
    """Trouve l'élément qui correspond au nom de cfg (ou à un de ses anciens noms),
    de préférence celui déjà dans la bonne catégorie et qui a déjà le bon nom."""
    cles = {cle(n) for n in [cfg["nom"], *cfg.get("avant", [])]}
    candidats = [e for e in elements if cle(e.name) in cles and e.id not in deja_pris]
    candidats.sort(key=lambda e: (getattr(e, "category_id", None) != categorie_id,
                                  cle(e.name) != cle(cfg["nom"])))
    return candidats[0] if candidats else None


def bilan(changements):
    if not changements:
        return "·  déjà OK"
    return "🔧 mis à jour (" + ", ".join(LIBELLES.get(k, k) for k in changements) + ")"


def salon_de(nom):
    return etat.salons.get(nom, (None, None))[0]


# ── Permissions ──────────────────────────────────────────────────────────

def ajouter(perms, cible, **droits):
    """Ajoute des droits pour un rôle (ignoré si le rôle n'existe pas)."""
    if cible is not None:
        perms.setdefault(cible, discord.PermissionOverwrite()).update(**droits)


def perms_privees(guild, roles, noms, ou):
    """Personne ne voit, sauf ces rôles et les admins."""
    perms = {}
    ajouter(perms, guild.default_role, view_channel=False)
    for nom in dict.fromkeys([*noms, ROLE_ADMINS]):
        if nom not in roles:
            print(f"  ⚠️  {ou} : rôle « {nom} » introuvable dans ROLES")
        ajouter(perms, roles.get(nom), view_channel=True)
    return perms


def perms_categorie(guild, roles, cfg):
    return perms_privees(guild, roles, cfg["prive"], cfg["nom"]) if cfg.get("prive") else {}


def perms_salon(guild, roles, perms_cat, cfg):
    if cfg.get("prive"):  # salon réservé, même dans une catégorie ouverte
        perms = perms_privees(guild, roles, cfg["prive"], cfg["nom"])
    else:                 # sinon, mêmes permissions que la catégorie
        perms = {cible: discord.PermissionOverwrite.from_pair(*po.pair()) for cible, po in perms_cat.items()}
    if cfg.get("lecture_seule"):
        ajouter(perms, guild.default_role, send_messages=False)
        ajouter(perms, roles.get(ROLE_ADMINS), send_messages=True)
        ajouter(perms, roles.get(ROLE_BOTS), view_channel=True, send_messages=True)
    if cfg["nom"] == SALON_LOGS:  # les Admins lisent l'historique, mais ne peuvent ni écrire ni l'effacer
        ajouter(perms, roles.get(ROLE_ADMINS), send_messages=False, manage_messages=False)
    if cfg["nom"] == SALON_REGLES:
        # on ne peut que cliquer sur les réactions déjà posées par le bot
        ajouter(perms, guild.default_role, add_reactions=False)
    return perms


def signature(perms):
    """Version comparable de permissions, pour savoir s'il faut les mettre à jour."""
    resultat = {}
    for cible, po in perms.items():
        autorise, refuse = po.pair()
        if autorise.value or refuse.value:
            resultat[cible.id] = (autorise.value, refuse.value)
    return resultat


# ── Rôles ────────────────────────────────────────────────────────────────

async def appliquer_roles(guild):
    print("\nRÔLES")
    roles, deja_pris = {}, set()
    existants = [r for r in guild.roles if not r.managed and not r.is_default()]
    for cfg in ROLES:
        voulu = {"name": cfg["nom"], "colour": discord.Colour(cfg["couleur"]),
                 "hoist": cfg["a_part"], "mentionable": cfg["mentionnable"]}
        if "droits" in cfg:
            voulu["permissions"] = cfg["droits"]
        role = chercher(existants, cfg, deja_pris)
        if role is None:
            role = await guild.create_role(**{"permissions": discord.Permissions.none(), **voulu})
            print(f"  ✅ créé : {cfg['nom']}")
        else:
            changements = {k: v for k, v in voulu.items() if getattr(role, k) != v}
            if role.name.replace("\ufe0f", "") == cfg["nom"].replace("\ufe0f", ""):
                changements.pop("name", None)  # même nom (Discord retire parfois un caractère invisible)
            try:
                if changements:
                    await role.edit(**changements)
                print(f"  {bilan(changements)} : {cfg['nom']}")
            except discord.Forbidden:
                print(f"  ⚠️  {cfg['nom']} est au-dessus du rôle du bot, je ne peux pas le modifier")
        roles[cfg["nom"]] = role
        deja_pris.add(role.id)
    return roles


async def ordonner_roles(guild, roles):
    """Range les rôles de la config dans l'ordre de ROLES, dans les places qu'ils occupent déjà.
    Discord peut donner la même position à plusieurs rôles (il les départage alors par ancienneté) :
    on compare donc l'ordre vraiment affiché, et on renumérote tous les rôles sous celui du bot."""
    try:
        frais = {r.id: r for r in await guild.fetch_roles()}  # positions à jour, demandées à Discord
        nos = [frais[roles[c["nom"]].id] for c in ROLES if c["nom"] in roles and roles[c["nom"]].id in frais]
        if sorted(nos, reverse=True) == nos:  # sorted() range les rôles comme Discord les affiche
            print("  ·  déjà OK : ordre des rôles")
            return
        ordre = sorted(r for r in frais.values() if not r.is_default())  # du plus bas au plus haut
        haut = max(frais[r.id] for r in guild.me.roles if r.id in frais)  # le plus haut rôle du bot
        dessous = ordre[:ordre.index(haut)] if haut in ordre else []      # ce que le bot peut déplacer
        if all(r in dessous for r in nos) and len(dessous) < haut.position:
            voulu = list(dessous)
            places = [i for i, r in enumerate(dessous) if r in nos]
            for i, r in zip(places, reversed(nos)):  # nos rôles dans nos places, du bas vers le haut
                voulu[i] = r
            await guild.edit_role_positions(positions={r: p for p, r in enumerate(voulu, 1) if r.position != p})
            print("  🔧 rôles rangés dans l'ordre de la config")
            return
    except discord.HTTPException:
        pass
    bot = guild.self_role.name if guild.self_role else client.user.name
    print(f"  ⚠️  impossible de ranger les rôles : dans Paramètres du serveur → Rôles, glisse « {bot} » "
          f"tout en haut et « {ROLES[0]['nom']} » juste en dessous, puis relance le script")


async def donner_role(guild, membre_id, role):
    if role is None:
        return
    try:
        membre = guild.get_member(membre_id) or await guild.fetch_member(membre_id)
        if role in membre.roles:
            print(f"  ·  déjà OK : {role.name} → {membre.display_name}")
        else:
            await membre.add_roles(role)
            print(f"  ✅ donné : {role.name} → {membre.display_name}")
    except discord.HTTPException:
        print(f"  ⚠️  impossible de donner le rôle {role.name}")


# ── Catégories et salons ─────────────────────────────────────────────────

async def ranger(objet, freres, precedent, **deplacement):
    """Place `objet` juste après `precedent` parmi `freres`, ou en premier s'il n'y a pas de
    précédent. Ne fait rien s'il y est déjà (un ordre changé à la main est donc respecté)."""
    ids = [c.id for c in sorted(freres, key=lambda c: (c.position, c.id))]
    if objet.id in ids:
        i = ids.index(objet.id)
        if (ids[i - 1] if i > 0 else None) == (precedent.id if precedent else None):
            return
    try:
        if precedent is None:
            await objet.move(beginning=True, **deplacement)
        else:
            await objet.move(after=precedent, **deplacement)
    except ValueError:  # discord.py n'a pas encore vu le salon précédent : on range à la fin
        await objet.move(end=True, **deplacement)
    await asyncio.sleep(PAUSE)  # le temps que Discord confirme le nouvel ordre


def freres_de(guild, classe, categorie):
    return [s for s in guild.channels if isinstance(s, classe) and s.category_id == categorie.id]


async def creer_salon(guild, categorie, cfg, perms):
    if cfg["type"] == "texte":
        return await guild.create_text_channel(cfg["nom"], category=categorie, overwrites=perms,
                                               topic=cfg["sujet"])
    return await guild.create_voice_channel(cfg["nom"], category=categorie, overwrites=perms,
                                            user_limit=cfg["limite"])


async def mettre_a_jour_salon(salon, cfg, perms):
    changements = {}
    if not meme_nom(salon.name, cfg["nom"]):
        changements["name"] = cfg["nom"]
    if signature(salon.overwrites) != signature(perms):
        changements["overwrites"] = perms
    if cfg["type"] == "texte" and cfg["sujet"] and salon.topic != cfg["sujet"]:
        changements["topic"] = cfg["sujet"]
    if cfg["type"] == "vocal" and salon.user_limit != cfg["limite"]:
        changements["user_limit"] = cfg["limite"]
    if getattr(salon, "nsfw", False):  # un salon 18+ échappe au filtre -18 de Discord
        changements["nsfw"] = False
    if changements:
        await salon.edit(**changements)
    return changements


async def appliquer_salons(guild, roles):
    geres = set()  # ids de tout ce qui vient de la config
    salons = {}    # nom dans la config → (salon, sa catégorie dans la config)
    precedente = None
    for cfg_cat in CATEGORIES:
        perms_cat = perms_categorie(guild, roles, cfg_cat)
        categorie = chercher(guild.categories, cfg_cat, geres)
        if categorie is None:
            categorie = await guild.create_category(cfg_cat["nom"], overwrites=perms_cat)
            await ranger(categorie, guild.categories, precedente)
            print(f"\n{cfg_cat['nom']}   ✅ créée")
        else:
            changements = {}
            if not meme_nom(categorie.name, cfg_cat["nom"]):
                changements["name"] = cfg_cat["nom"]
            if signature(categorie.overwrites) != signature(perms_cat):
                changements["overwrites"] = perms_cat
            if changements:
                await categorie.edit(**changements)
            print(f"\n{cfg_cat['nom']}   {bilan(changements)}")
        geres.add(categorie.id)
        precedente = categorie

        precedents = {"texte": None, "vocal": None}  # salon d'avant, du même type, dans la catégorie
        for cfg in cfg_cat["salons"]:
            perms = perms_salon(guild, roles, perms_cat, cfg)
            classe = discord.TextChannel if cfg["type"] == "texte" else discord.VoiceChannel
            salon = chercher([s for s in guild.channels if isinstance(s, classe)], cfg, geres, categorie.id)
            if salon is None:
                salon = await creer_salon(guild, categorie, cfg, perms)
                await ranger(salon, freres_de(guild, classe, categorie), precedents[cfg["type"]])
                print(f"  ✅ créé : {cfg['nom']}")
                if not meme_nom(salon.name, cfg["nom"]):
                    print(f"  ⚠️  Discord l'a appelé « {salon.name} » : mets ce nom-là dans la config")
            else:
                changements = {}
                if salon.category_id != categorie.id:  # salon à déplacer dans cette catégorie
                    await ranger(salon, freres_de(guild, classe, categorie), precedents[cfg["type"]],
                                 category=categorie)
                    changements["category"] = categorie
                changements.update(await mettre_a_jour_salon(salon, cfg, perms))
                print(f"  {bilan(changements)} : {cfg['nom']}")
            precedents[cfg["type"]] = salon
            geres.add(salon.id)
            salons.setdefault(cfg["nom"], (salon, cfg_cat, cfg))
    return geres, salons


# ── Réglages du serveur ──────────────────────────────────────────────────

async def appliquer_reglages(guild, roles, salons):
    print("\nRÉGLAGES DU SERVEUR")
    if guild.default_role.permissions != DROITS_TOUT_LE_MONDE:  # @everyone : tout le monde, même sans rôle
        await guild.default_role.edit(permissions=DROITS_TOUT_LE_MONDE)
        print("  🔧 droits de tout le monde remis comme dans la config")
    else:
        print("  ·  déjà OK : droits de tout le monde")
    if guild.default_notifications != NOTIFICATIONS_PAR_DEFAUT:
        await guild.edit(default_notifications=NOTIFICATIONS_PAR_DEFAUT)
        print("  🔧 notifications par défaut : @mentions seulement")
    else:
        print("  ·  déjà OK : notifications par défaut en @mentions seulement")
    if guild.explicit_content_filter != discord.ContentFilter.all_members:
        await guild.edit(explicit_content_filter=discord.ContentFilter.all_members)
        print("  🔧 filtre des images -18 de Discord activé pour tous les membres")
    else:
        print("  ·  déjà OK : filtre des images -18 de Discord pour tous les membres")

    arrivees = salons.get(SALON_ARRIVEES, (None, None))[0]
    if arrivees:
        if guild.system_channel is not None and guild.system_channel.id == arrivees.id:
            print(f"  ·  déjà OK : arrivées annoncées dans {SALON_ARRIVEES}")
        else:
            await guild.edit(system_channel=arrivees)
            print(f"  🔧 arrivées annoncées dans {SALON_ARRIVEES}")

    if not MODE_COMMUNAUTE:
        return
    regles = salons.get(SALON_REGLES, (None, None))[0]
    infos = salons.get(SALON_INFOS_DISCORD, (None, None))[0]
    if regles is None or infos is None:
        print("  ⚠️  mode Communauté : SALON_REGLES et SALON_INFOS_DISCORD doivent être dans la config")
        return
    if "COMMUNITY" in guild.features:
        print("  ·  déjà OK : mode Communauté")
    else:
        niveau = guild.verification_level
        if niveau.value < discord.VerificationLevel.low.value:
            niveau = discord.VerificationLevel.low  # e-mail vérifié obligatoire
        try:
            await guild.edit(community=True, rules_channel=regles, public_updates_channel=infos,
                             verification_level=niveau, explicit_content_filter=discord.ContentFilter.all_members)
            print("  ✅ mode Communauté activé")
        except discord.HTTPException as erreur:
            print(f"  ⚠️  mode Communauté pas activé : {erreur.text or erreur}")
            return
    try:
        await appliquer_onboarding(guild, roles, salons)
    except discord.HTTPException as erreur:
        print(f"  ⚠️  questions d'arrivée pas configurées : {erreur.text or erreur}")
        print("     → tu peux les faire à la main : Paramètres du serveur → Onboarding")
    if "MEMBER_VERIFICATION_GATE_ENABLED" in guild.features:
        print("  ·  déjà OK : règles à accepter avant de parler")
    else:
        print("  ⚠️  règles à accepter avant de parler : pas encore activées (voir tout en bas)")


def signature_onboarding(active, mode, ids_par_defaut, questions):
    return (active, mode, frozenset(ids_par_defaut), tuple(
        (q.title, q.type, q.single_select, q.required, q.in_onboarding, tuple(
            (o.title, o.description or "", str(o.emoji or ""), frozenset(o.role_ids), frozenset(o.channel_ids))
            for o in q.options))
        for q in questions))


def construire_onboarding(roles, salons, avec_vocaux, avec_salons):
    """Salons par défaut (tous les salons ouverts à tous) + la question d'arrivée."""
    def garder(salon):
        return avec_vocaux or isinstance(salon, discord.TextChannel)
    publics = [s for s, cat, cfg in salons.values() if not cat.get("prive") and not cfg.get("prive") and garder(s)]
    choix = []
    for emoji, titre, description, noms_roles in QUESTION_ARRIVEE["choix"]:
        siens = [s.id for s, cat, cfg in salons.values()
                 if not cfg.get("prive") and set(noms_roles) & set(cat.get("prive") or []) and garder(s)]
        choix.append(discord.OnboardingPromptOption(
            title=titre, emoji=emoji, description=description,
            roles=[roles[n] for n in noms_roles if n in roles], channels=siens if avec_salons else []))
    question = discord.OnboardingPrompt(type=discord.OnboardingPromptType.multiple_choice,
                                        title=QUESTION_ARRIVEE["titre"], options=choix, single_select=False,
                                        required=QUESTION_ARRIVEE["obligatoire"], in_onboarding=True)
    return publics, question


async def appliquer_onboarding(guild, roles, salons):
    actuel = await guild.onboarding()
    actuel = signature_onboarding(actuel.enabled, actuel.mode, actuel.default_channel_ids, actuel.prompts)
    # Version complète d'abord. Si Discord la refuse : sans les vocaux, puis sans les salons dans les réponses.
    versions = [construire_onboarding(roles, salons, vocaux, salons_dans_reponses)
                for vocaux, salons_dans_reponses in ((True, True), (False, True), (False, False))]
    for publics, question in versions:
        if actuel == signature_onboarding(True, discord.OnboardingMode.default, [s.id for s in publics], [question]):
            print("  ·  déjà OK : question d'arrivée (choix des rôles)")
            return
    for n, (publics, question) in enumerate(versions):
        try:
            await guild.edit_onboarding(prompts=[question], default_channels=publics, enabled=True,
                                        mode=discord.OnboardingMode.default)
            print("  ✅ question d'arrivée configurée : chacun choisit ses rôles en arrivant")
            return
        except discord.HTTPException:
            if n == len(versions) - 1:
                raise


async def appliquer_automod(guild, roles, salons):
    if not AUTOMOD:
        return
    print("\nAUTOMOD (actif même bot éteint, alertes dans #logs)")
    logs = salons.get(SALON_LOGS, (None, None))[0]
    alerte = [discord.AutoModRuleAction(channel_id=logs.id)] if logs else []
    exemptes = [roles[n] for n in (ROLE_NACTIMEL, ROLE_ADMINS) if n in roles]
    type_ = discord.AutoModRuleTriggerType
    voulues = [
        ("🥛 Anti-spam", discord.AutoModTrigger(type=type_.spam),
         [discord.AutoModRuleAction(custom_message="Message bloqué : ça ressemble à du spam.")]),
        ("🥛 Anti-spam de mentions",
         discord.AutoModTrigger(type=type_.mention_spam, mention_limit=5, mention_raid_protection=True),
         [discord.AutoModRuleAction(custom_message="Trop de mentions dans un seul message."),
          discord.AutoModRuleAction(duration=datetime.timedelta(minutes=10))]),
        ("🥛 Anti-pub Discord",
         discord.AutoModTrigger(type=type_.keyword,
                                regex_patterns=[r"(discord\.gg|discord(app)?\.com/invite|dsc\.gg)/\S+"]),
         [discord.AutoModRuleAction(custom_message="Pas de pub pour d'autres serveurs sans l'accord d'un admin.")]),
        ("🥛 Anti-contenu sexuel",  # liste de mots tenue à jour par Discord
         discord.AutoModTrigger(type=type_.keyword_preset, presets=discord.AutoModPresets(sexual_content=True)),
         [discord.AutoModRuleAction(custom_message="Message bloqué : pas de contenu -18 ici.")]),
        ("🥛 Anti-liens -18",
         discord.AutoModTrigger(type=type_.keyword, keyword_filter=[f"*{site}*" for site in SITES_18]),
         [discord.AutoModRuleAction(custom_message="Message bloqué : pas de liens -18 ici.")]),
    ]
    existantes = await guild.fetch_automod_rules()
    uniques = (type_.spam, type_.mention_spam, type_.keyword_preset)  # une seule règle possible de ces types
    for nom, declencheur, actions in voulues:
        deja = next((r for r in existantes if r.name == nom
                     or (declencheur.type in uniques and r.trigger.type == declencheur.type)), None)
        if deja is None:
            try:
                await guild.create_automod_rule(name=nom, event_type=discord.AutoModRuleEventType.message_send,
                                                trigger=declencheur, actions=actions + alerte, enabled=True,
                                                exempt_roles=exemptes)
                print(f"  ✅ créée : {nom}")
            except discord.HTTPException as erreur:
                print(f"  ⚠️  {nom} : {erreur.text or erreur}")
        elif declencheur.type == type_.keyword_preset and not deja.trigger.presets.sexual_content:
            # une règle de mots signalés faite à la main existait déjà : on y ajoute le contenu sexuel
            presets = deja.trigger.presets
            presets.sexual_content = True
            try:
                await deja.edit(trigger=discord.AutoModTrigger(type=type_.keyword_preset, presets=presets,
                                                               allow_list=deja.trigger.allow_list))
                print(f"  🔧 contenu sexuel ajouté à : {deja.name}")
            except discord.HTTPException as erreur:
                print(f"  ⚠️  {deja.name} : {erreur.text or erreur}")
        else:
            print(f"  ·  déjà OK : {deja.name}")


def messages_voulus():
    """{salon: (texte, réactions à poser)} — plus aucune réaction depuis le plan B."""
    voulus = {nom: (contenu, []) for nom, contenu in MESSAGES.items()}
    voulus[SALON_CLASSEMENT] = (texte_classement(charger_classement()), [])  # remis à jour après chaque battle
    return voulus


def avec_liens(contenu, salons):
    """« #nom » d'un salon de la config → lien cliquable vers ce salon."""
    for nom in sorted(salons, key=len, reverse=True):
        contenu = contenu.replace("#" + nom, salons[nom][0].mention)
    return contenu


async def appliquer_messages(guild, salons):
    print("\nMESSAGES")
    postes = {}
    for nom_salon, (brut, reactions) in messages_voulus().items():
        salon = salons.get(nom_salon, (None, None))[0]
        if salon is None:
            print(f"  ⚠️  salon « {nom_salon} » introuvable dans la config")
            continue
        contenu = avec_liens(brut.strip(), salons)
        le_mien = None  # le plus ancien message du bot dans ce salon
        async for message in salon.history(limit=None, oldest_first=True):
            if message.author.id == guild.me.id:
                le_mien = message
                break
        if le_mien is None:  # sans ping : le classement cite des membres
            le_mien = await salon.send(contenu, allowed_mentions=discord.AllowedMentions.none())
            print(f"  ✅ posté : {nom_salon}")
        elif le_mien.content != contenu:
            await le_mien.edit(content=contenu)
            print(f"  🔧 mis à jour : {nom_salon}")
        else:
            print(f"  ·  déjà OK : {nom_salon}")
        en_trop = any(str(r.emoji) not in reactions for r in le_mien.reactions)
        if en_trop:  # ex : les anciens ✅ / ❌ sous les règles
            await le_mien.clear_reactions()
            print(f"  🔧 anciennes réactions retirées : {nom_salon}")
        for emoji in reactions:
            if en_trop or not any(str(r.emoji) == emoji and r.me for r in le_mien.reactions):
                await le_mien.add_reaction(emoji)
        postes[nom_salon] = le_mien
    return postes


def lister_hors_config(guild, geres, roles):
    salons = [s for s in guild.channels if s.id not in geres]
    autres_roles = [r for r in guild.roles if not (r.is_default() or r.managed or r in roles.values())]
    if salons or autres_roles:
        print("\nPAS DANS LA CONFIG (je n'y touche pas, supprime à la main si tu n'en veux plus)")
        for s in salons:
            genre = "catégorie" if isinstance(s, discord.CategoryChannel) else "salon"
            print(f"  - {genre} {s.name}")
        for r in autres_roles:
            print(f"  - rôle {r.name}")


# ═════════════════════════════════════════════════════════════════════════
#  EN OPTION — seulement si RESTER_EN_LIGNE = True (NBot allumé)
# ═════════════════════════════════════════════════════════════════════════

def en_ligne(guild_id):
    """NBot est resté allumé (RESTER_EN_LIGNE) et l'événement vient de notre serveur."""
    return etat.pret and guild_id == etat.guild.id


def actif(guild_id):
    """Pour l'historique dans #logs : seulement si HISTORIQUE_NBOT."""
    return HISTORIQUE_NBOT and en_ligne(guild_id)


@client.event
async def on_message(message):
    # discord.Client n'accepte qu'un seul on_message : propositions ET battles d'aura passent ici
    if message.guild is None or not en_ligne(message.guild.id) or message.author.bot:
        return
    propositions = salon_de(SALON_PROPOSITIONS)
    if propositions is not None and message.channel.id == propositions.id:
        for emoji in ("👍", "👎"):
            try:
                await message.add_reaction(emoji)
            except discord.HTTPException:
                pass
        return
    arene = salon_de(SALON_BATTLE)
    if arene is None or message.channel.id != arene.id:
        return
    mots = message.content.lower().split()
    if mots and mots[0] == "!battle":
        nombres = [int(mot) for mot in mots[1:] if mot.isdigit()]  # la durée, où qu'elle soit
        duree = max(15, min(300, nombres[0] if nombres else BATTLE_DUREE))
        defies = [m for m in message.mentions if not m.bot and m.id != message.author.id]
        if arene.id in battles:
            await message.reply("⚡ Une battle ou un défi est déjà en cours ici : attends la fin !",
                                mention_author=False)
        elif message.mentions and not defies:
            await message.reply("⚔️ Tague quelqu'un d'autre que toi (et pas un bot) pour le défier !",
                                mention_author=False)
        elif defies:
            await lancer_defi(arene, message.author, defies, duree)
        else:
            await lancer_battle(arene, message.author, duree)
        return
    battle = battles.get(arene.id)
    if battle is not None and battle.en_cours:
        await compter(battle, message)


# ── Battle d'aura ────────────────────────────────────────────────────────

CRITIQUE = 0.1   # 1 chance sur 10 qu'un post fasse un coup critique : son aura ×3
EMOTE_DISCORD = re.compile(r"<a?:\w+:\d+>")  # émote d'un serveur, écrite <:nom:id> dans le message
LIEN = re.compile(r"https?://\S+")
# Sites du menu GIF de Discord : Tenor, puis Klipy depuis 2026 (Google a fermé l'API de Tenor).
# Si Discord change encore de fournisseur, ajouter son nom de domaine ici.
SITES_GIF = ("tenor.com", "giphy.com", "klipy.com")


def lien_gif(lien):
    """Un lien qui vient vraiment d'un site de SITES_GIF (ou d'un de ses sous-domaines) : pas un
    lien vers n'importe quel site qui contiendrait juste « tenor.com » quelque part."""
    try:
        site = (urlsplit(lien).hostname or "").lower()
    except ValueError:
        return False
    return any(site == gif or site.endswith("." + gif) for gif in SITES_GIF)


class Battle:
    """Une battle ou un duel dans un salon (elle disparaît de `battles` à la fin du chrono)."""
    def __init__(self, joueurs=None):
        self.joueurs = joueurs             # None : tout le salon joue ; sinon les ids des joueurs du duel
        self.en_cours = joueurs is None    # un duel ne commence qu'une fois le défi accepté
        self.attendus = set()              # défiés qui n'ont pas encore cliqué sur ⚔️
        self.message_defi = None           # id du message du défi, sous lequel on clique sur ⚔️
        self.tous_prets = asyncio.Event()  # déclenché quand tous les défiés ont accepté
        self.aura = {}     # id du membre → aura gagnée avec ses posts
        self.noms = {}     # id du membre → sa mention
        self.auteurs = {}  # id d'un post qui a rapporté de l'aura → id de son auteur
        self.reactions = {}  # id de ce post → {id de qui a réagi : nombre de ses réactions dessus}


battles = {}  # id du salon → la battle en cours


def medias(message):
    """(photos, GIF, autocollants, émotes) d'un message. Les liens vers des images ne comptent pas :
    seules les pièces jointes passent par le filtre -18 (les GIF du menu de Discord, eux, comptent)."""
    photos = gifs = 0
    for fichier in message.attachments:
        genre = (fichier.content_type or "").split(";")[0].strip()
        if genre == "image/gif" or fichier.filename.lower().endswith(".gif"):
            gifs += 1
        elif genre.startswith("image/"):
            photos += 1
    gifs += sum(lien_gif(lien) for lien in LIEN.findall(message.content))  # le menu GIF de Discord
    reste = LIEN.sub(" ", EMOTE_DISCORD.sub(" ", message.content))
    emotes = len(EMOTE_DISCORD.findall(message.content)) + sum(unicodedata.category(c) == "So" for c in reste)
    return photos, gifs, len(message.stickers), emotes


def aura_du_message(message):
    """L'aura que rapporte un message, avant le coup critique (0 s'il n'y a rien qui compte)."""
    photos, gifs, autocollants, emotes = medias(message)
    return (photos * AURA["photo"] + gifs * AURA["gif"] + autocollants * AURA["autocollant"]
            + min(emotes, EMOTES_MAX) * AURA["emote"])


async def compter(battle, message):
    if battle.joueurs is not None and message.author.id not in battle.joueurs:
        return  # duel : les spectateurs ne marquent pas (mais leurs réactions comptent)
    aura = aura_du_message(message)
    if aura == 0:
        return
    critique = random.random() < CRITIQUE
    if critique:
        aura *= 3
    auteur = message.author.id
    battle.aura[auteur] = battle.aura.get(auteur, 0) + aura
    battle.noms[auteur] = message.author.mention
    battle.auteurs[message.id] = auteur
    if critique:
        try:
            await message.add_reaction("💥")
        except discord.HTTPException:
            pass


async def chrono(battle, salon, duree, annonce):
    """Lance le chrono, puis annonce le podium. `annonce` : le début du message de départ."""
    sans_ping = discord.AllowedMentions.none()
    battle.en_cours = True
    await salon.send(f"{annonce}\n⏱️ **{duree} secondes**, top départ ! Photo +{AURA['photo']} · "
                     f"GIF +{AURA['gif']} · autocollant +{AURA['autocollant']} · émote +{AURA['emote']} · "
                     f"chaque personne qui réagit à ton post +{AURA['reaction']} · parfois un coup critique 💥 ×3",
                     allowed_mentions=sans_ping)
    if duree >= 25:
        await asyncio.sleep(duree - 10)
        await salon.send("⏳ **Plus que 10 secondes !**")
        await asyncio.sleep(10)
    else:
        await asyncio.sleep(duree)
    battles.pop(salon.id, None)  # chrono fini : plus rien ne compte, réactions comprises
    total = totaux(battle)
    marqueurs = sum(1 for aura in total.values() if aura > 0)
    fin = ""
    if marqueurs >= 2:
        fin = await mettre_a_jour_classement(total)
    elif marqueurs == 1:
        fin = "\n\n🙈 Un seul joueur a marqué : cette battle ne compte pas pour le classement."
    await salon.send("🛑 **STOP !**\n\n" + resultats(battle) + fin, allowed_mentions=sans_ping)


async def lancer_battle(salon, auteur, duree):
    """/battle (ou « !battle 30 ») sans adversaire : battle ouverte à tout le salon."""
    battle = Battle()
    battles[salon.id] = battle
    try:
        await chrono(battle, salon, duree, f"⚡ **BATTLE D'AURA** lancée par {auteur.mention} : "
                     "spammez vos émotes, GIF, photos et autocollants qui ont le plus d'aura 🗿")
    finally:
        battles.pop(salon.id, None)


async def lancer_defi(salon, auteur, defies, duree):
    """/battle avec adversaire(s) (ou « !battle @pseudo 30 ») : duel, qui commence quand les
    défiés ont cliqué sur ⚔️."""
    battle = Battle(joueurs=[auteur.id])
    battles[salon.id] = battle
    battle.attendus = {d.id for d in defies}
    for membre in (auteur, *defies):
        battle.noms[membre.id] = membre.mention
    noms_defies = " et ".join(d.mention for d in defies)
    seul = len(defies) == 1
    try:
        defi = await salon.send(
            f"⚔️ {auteur.mention} défie {noms_defies} en duel d'aura ({duree} secondes) ! "
            f"{'Clique' if seul else 'Cliquez'} sur ⚔️ sous ce message pour accepter, "
            f"{'tu as' if seul else 'vous avez'} {DEFI_ATTENTE} secondes.",
            allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=defies))  # ping les défiés
        battle.message_defi = defi.id
        try:
            await defi.add_reaction("⚔️")
        except discord.HTTPException:
            pass
        try:
            await asyncio.wait_for(battle.tous_prets.wait(), timeout=DEFI_ATTENTE)
        except asyncio.TimeoutError:
            pass  # temps écoulé : on joue avec ceux qui ont accepté, s'il y en a
        acceptes = [d for d in defies if d.id not in battle.attendus]
        if not acceptes:
            verbe = "n'a" if seul else "n'ont"
            await salon.send(f"⌛ {noms_defies} {verbe} pas accepté à temps : défi annulé.",
                             allowed_mentions=discord.AllowedMentions.none())
            return
        battle.joueurs += [d.id for d in acceptes]
        joueurs = " vs ".join(battle.noms[j] for j in battle.joueurs)
        await chrono(battle, salon, duree, f"⚡ **DUEL D'AURA** : {joueurs} ! Seuls les joueurs marquent, "
                                           "les autres peuvent réagir à leurs posts pour leur donner de l'aura.")
    finally:
        battles.pop(salon.id, None)


MEDAILLES = {1: "🥇", 2: "🥈", 3: "🥉"}


def totaux(battle):
    """{id du joueur: aura de ses posts + réactions reçues}. En duel, chaque joueur y est, même à 0."""
    total = {joueur: 0 for joueur in battle.joueurs or []}
    for membre, aura in battle.aura.items():
        total[membre] = total.get(membre, 0) + aura
    for post, auteur in battle.auteurs.items():
        total[auteur] += AURA["reaction"] * len(battle.reactions.get(post, {}))
    return total


def resultats(battle):
    """Le message de fin : aura des posts + réactions reçues, du plus fort au plus faible."""
    total = totaux(battle)
    if not total or max(total.values()) == 0:
        return "💀 Personne n'a posté d'aura… battle annulée."
    classement = sorted(total.items(), key=lambda paire: paire[1], reverse=True)
    meilleur = classement[0][1]
    gagnants = [battle.noms[membre] for membre, aura in classement if aura == meilleur]
    if len(gagnants) == 1:
        quoi = "le duel" if battle.joueurs else "la battle"
        titre = f"🏆 {gagnants[0]} gagne {quoi} d'aura avec **{meilleur} aura** ! +∞ aura 🗿"
    else:
        titre = f"🤝 Égalité parfaite entre {' et '.join(gagnants)} avec **{meilleur} aura** !"
    lignes = []
    for membre, aura in classement[:10]:
        rang = 1 + sum(1 for _, autre in classement if autre > aura)  # ex aequo = même rang
        lignes.append(f"{MEDAILLES.get(rang, str(rang) + '.')} {battle.noms[membre]} — {aura} aura")
    return titre + "\n\n" + "\n".join(lignes)


# ── Classement d'aura (#🏆・classement-aura), saisons et 🗿 Légende de l'aura ─────

FICHIER_AURA = os.path.join(DOSSIER_DONNEES, "aura.json")
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
        "octobre", "novembre", "décembre"]


def saison_actuelle():
    """« 2026-12 » : une saison par mois, à l'heure de Paris (une seule, pour toujours, si SAISONS = False)."""
    return maintenant().strftime("%Y-%m") if SAISONS else "toujours"


def nom_saison(code):
    """« 2026-12 » → « décembre 2026 »."""
    try:
        annee, mois = code.split("-")
        return f"{MOIS[int(mois) - 1]} {annee}"
    except (ValueError, IndexError):
        return code


def charger_classement():
    """aura.json, toutes les données de NBot : {"saison": "2026-12",
    "scores": {"id": {"aura": …, "victoires": …, "defis": …}},
    "palmares": [{"saison": "2026-11", "podium": [["id", aura], …]}, …],
    "anniversaires": {"id": "MM-JJ"}, "anniversaires_fetes": "AAAA-MM-JJ", "matin_fait": "AAAA-MM-JJ",
    "matin_tagues": [id, ...],
    "temps_de_jeu": {"periode": "AAAA-MM-JJ", "joueurs": {"id": {"secondes": n, "jeux": {"nom": n}}}},
    "temps_de_jeu_exclus": [id, ...],
    "defi_jour": {"jour": "AAAA-MM-JJ", "message": id, "theme": …}, "themes_recents": […]}.
    Les clés après "palmares" n'apparaissent qu'une fois utilisées."""
    vide = {"saison": saison_actuelle(), "scores": {}, "palmares": []}
    try:
        with open(FICHIER_AURA, encoding="utf-8") as f:
            donnees = json.load(f)
    except FileNotFoundError:
        return vide
    except ValueError:  # fichier abîmé : on le met de côté au lieu de l'écraser
        try:
            os.replace(FICHIER_AURA, FICHIER_AURA + ".illisible")
        except OSError:
            pass
        print("  ⚠️  aura.json était illisible : mis de côté (aura.json.illisible), le classement repart de zéro")
        return vide
    if "scores" not in donnees:  # ancien format, d'avant les saisons : il compte pour la saison en cours
        donnees = {"saison": saison_actuelle(), "scores": donnees, "palmares": []}
    return donnees


def sauver_classement(donnees):
    temporaire = FICHIER_AURA + ".tmp"
    with open(temporaire, "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=1)
    os.replace(temporaire, FICHIER_AURA)  # remplacé d'un coup : jamais de fichier à moitié écrit


def tries(scores):
    """[(id, score)] du plus fort au plus faible (à égalité d'aura, le plus de victoires d'abord)."""
    return sorted(((membre, score) for membre, score in scores.items() if score["aura"] > 0),
                  key=lambda paire: (paire[1]["aura"], paire[1].get("victoires", 0)), reverse=True)


def champions(saison_finie):
    """Les ids du n°1 d'une saison du palmarès (ex aequo compris)."""
    podium = saison_finie["podium"]
    return [membre for membre, aura in podium if aura == podium[0][1]]


def texte_classement(donnees):
    """Le message du classement (« #salon » y devient un lien, comme dans MESSAGES)."""
    scores = donnees["scores"]
    titre = "🏆 **Classement d'aura**"
    if SAISONS:
        titre = f"🏆 **Classement d'aura — saison de {nom_saison(donnees['saison'])}**"
    lignes = []
    for membre, score in tries(scores)[:CLASSEMENT_TOP]:
        rang = 1 + sum(1 for autre in scores.values() if autre["aura"] > score["aura"])  # ex aequo = même rang
        victoires = score.get("victoires", 0)
        bonus = f" · {victoires} victoire{'s' if victoires > 1 else ''}" if victoires else ""
        lignes.append(f"{MEDAILLES.get(rang, str(rang) + '.')} <@{membre}> — **{score['aura']}** aura{bonus}")
    corps = "\n".join(lignes) or "Personne n'a encore d'aura" + (" cette saison" if SAISONS else "") + "…"
    bas = []
    if donnees["palmares"]:
        derniere = donnees["palmares"][-1]
        noms = " et ".join(f"<@{membre}>" for membre in champions(derniere))
        bas.append(f"🗿 Légende de {nom_saison(derniere['saison'])} : {noms}")
    comment = "battles, duels et défi du jour" if DEFI_DU_JOUR else "battles et duels"
    bas.append(f"Le n°1 reçoit le rôle **{ROLE_LEGENDE}**. Gagne de l'aura dans #{SALON_BATTLE} "
               f"({comment}) pour monter sur le podium !")
    return f"{titre} (top {CLASSEMENT_TOP})\n\n{corps}\n\n" + "\n".join(bas)


async def afficher_classement(donnees):
    """Réécrit le message de #🏆・classement-aura (ou en reposte un s'il a été supprimé)."""
    salon = salon_de(SALON_CLASSEMENT)
    if salon is None:
        return
    contenu = avec_liens(texte_classement(donnees), etat.salons)
    if etat.msg_classement is not None:
        try:
            await etat.msg_classement.edit(content=contenu)
            return
        except discord.HTTPException:
            pass  # message supprimé à la main : on en poste un nouveau
    try:
        etat.msg_classement = await salon.send(contenu, allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException as erreur:
        print(f"⚠️ classement pas affiché : {erreur}")


async def mettre_a_jour_classement(total):
    """Ajoute l'aura de la battle au classement de la saison ; renvoie la ligne à ajouter aux résultats."""
    await changer_de_saison_si_besoin(etat.guild, etat.roles, etat.salons)  # le mois a pu changer
    donnees = charger_classement()
    meilleur = max(total.values())
    for membre, aura in total.items():
        if aura > 0:
            score = donnees["scores"].setdefault(str(membre), {"aura": 0, "victoires": 0})
            score["aura"] += aura
            if aura == meilleur:
                score["victoires"] = score.get("victoires", 0) + 1
    try:
        sauver_classement(donnees)
    except OSError as erreur:
        print(f"⚠️ classement pas enregistré dans aura.json : {erreur}")
    await afficher_classement(donnees)
    await synchroniser_legende(etat.guild, etat.roles, donnees)
    salon = salon_de(SALON_CLASSEMENT)
    return f"\n\n📊 Classement mis à jour dans {salon.mention}" if salon is not None else ""


async def changer_de_saison_si_besoin(guild, roles, salons):
    """Au changement de mois : annonce le podium de la saison finie, le garde dans le palmarès et
    remet le classement à zéro. Vérifié au démarrage, chaque minute et après chaque battle ou défi."""
    if not SAISONS:
        return
    donnees = charger_classement()
    if donnees["saison"] == saison_actuelle():
        return
    finie = donnees["saison"]
    podium = [[membre, score["aura"]] for membre, score in tries(donnees["scores"])[:3]]
    if podium:
        donnees["palmares"].append({"saison": finie, "podium": podium})
    donnees["saison"], donnees["scores"] = saison_actuelle(), {}
    try:
        sauver_classement(donnees)
    except OSError as erreur:
        print(f"⚠️ nouvelle saison pas enregistrée dans aura.json : {erreur}")
        return
    print(f"  🏁 saison de {nom_saison(finie)} terminée : le classement repart à zéro")
    arene = salons.get(SALON_BATTLE, (None,))[0]
    if podium and arene is not None:
        lignes = []
        for membre, aura in podium:
            rang = 1 + sum(1 for _, autre in podium if autre > aura)
            lignes.append(f"{MEDAILLES.get(rang, str(rang) + '.')} <@{membre}> — **{aura}** aura")
        gagnants = champions(donnees["palmares"][-1])
        noms = " et ".join(f"<@{membre}>" for membre in gagnants)
        devient = "devient la légende" if len(gagnants) == 1 else "deviennent les légendes"
        try:
            await arene.send(f"🏁 **Fin de la saison d'aura de {nom_saison(finie)} !**\n\n" + "\n".join(lignes)
                             + f"\n\n🗿 {noms} {devient} de {nom_saison(finie)} ! Le classement repart à zéro : "
                             f"bienvenue dans la saison de {nom_saison(donnees['saison'])} ✨",
                             allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=True))
        except discord.HTTPException:
            pass
    await afficher_classement(donnees)
    await synchroniser_legende(guild, roles, donnees)


def legendes(donnees):
    """Qui doit avoir 🗿 Légende de l'aura : le n°1 de la saison (ex aequo compris). Tant que
    personne n'a marqué dans la nouvelle saison, la légende de la saison d'avant le garde."""
    classement = tries(donnees["scores"])
    if classement:
        meilleur = classement[0][1]["aura"]
        return {int(membre) for membre, score in classement if score["aura"] == meilleur}
    if donnees["palmares"]:
        return {int(membre) for membre in champions(donnees["palmares"][-1])}
    return set()


async def synchroniser_legende(guild, roles, donnees):
    """Donne le rôle au(x) n°1 et le retire à tous les autres : seul NBot décide qui l'a."""
    role = roles.get(ROLE_LEGENDE)
    if role is None or guild is None:
        return
    voulus = legendes(donnees)
    for membre in list(role.members):
        if membre.id not in voulus:
            try:
                await membre.remove_roles(role, reason="N'est pas n°1 du classement d'aura")
            except discord.HTTPException:
                print(f"⚠️ impossible de retirer {ROLE_LEGENDE} à {membre.display_name}")
    for membre_id in voulus:
        membre = guild.get_member(membre_id)
        if membre is not None and role not in membre.roles:  # None : parti du serveur
            try:
                await membre.add_roles(role, reason="N°1 du classement d'aura")
            except discord.HTTPException:
                print(f"⚠️ impossible de donner {ROLE_LEGENDE} à {membre.display_name}")


# ── Commande /battle ─────────────────────────────────────────────────────
# Discord propose les adversaires et la durée pendant qu'on tape. « !battle @pseudo 30 » marche aussi.

arbre = discord.app_commands.CommandTree(client)
DUREES = [discord.app_commands.Choice(name=nom, value=secondes) for nom, secondes in
          (("15 secondes", 15), ("30 secondes", 30), ("1 minute", 60), ("2 minutes", 120), ("5 minutes", 300))]


@arbre.command(name="battle", description="Défie quelqu'un en duel d'aura, ou lance une battle pour tout le salon")
@discord.app_commands.rename(duree="durée")
@discord.app_commands.describe(adversaire="Qui tu défies (laisse vide pour une battle ouverte à tout le salon)",
                               adversaire2="Un deuxième adversaire (facultatif)",
                               adversaire3="Un troisième adversaire (facultatif)",
                               duree=f"Durée du chrono ({BATTLE_DUREE} secondes si tu ne choisis pas)")
@discord.app_commands.choices(duree=DUREES)
async def commande_battle(interaction: discord.Interaction, adversaire: Optional[discord.Member] = None,
                          adversaire2: Optional[discord.Member] = None, adversaire3: Optional[discord.Member] = None,
                          duree: Optional[discord.app_commands.Choice[int]] = None):
    arene = salon_de(SALON_BATTLE)
    if not etat.pret or arene is None:
        await interaction.response.send_message("NBot démarre, réessaie dans quelques secondes.", ephemeral=True)
        return
    if interaction.channel_id != arene.id:
        await interaction.response.send_message(f"Les battles, c'est dans {arene.mention} !", ephemeral=True)
        return
    if arene.id in battles:
        await interaction.response.send_message("⚡ Une battle ou un défi est déjà en cours ici : attends la fin !",
                                                ephemeral=True)
        return
    choisis = [m for m in (adversaire, adversaire2, adversaire3) if m is not None]
    defies = list({m.id: m for m in choisis if not m.bot and m.id != interaction.user.id}.values())  # sans doublon
    if choisis and not defies:
        await interaction.response.send_message("⚔️ Choisis quelqu'un d'autre que toi (et pas un bot) !",
                                                ephemeral=True)
        return
    secondes = duree.value if duree is not None else BATTLE_DUREE
    await interaction.response.send_message("⚔️ Défi envoyé !" if defies else "⚡ C'est parti !", ephemeral=True)
    if arene.id in battles:  # quelqu'un a lancé une battle pendant ces quelques millisecondes
        return
    if defies:
        await lancer_defi(arene, interaction.user, defies, secondes)
    else:
        await lancer_battle(arene, interaction.user, secondes)


async def synchroniser_commandes(guild):
    """Enregistre les commandes slash sur le serveur (prêtes tout de suite, contrairement aux
    commandes globales). Refait à chaque démarrage en ligne : sans effet si rien n'a changé."""
    arbre.copy_global_to(guild=guild)
    try:
        await arbre.sync(guild=guild)
        print("  ✅ commandes /battle, /aura, /lfg et /anniversaire prêtes")
    except discord.HTTPException as erreur:
        print(f"  ⚠️  commandes slash pas enregistrées ({erreur.text or erreur}) : réinvite NBot depuis le "
              "Developer Portal (OAuth2 → URL Generator) avec « bot » ET « applications.commands » cochés")


def battle_du_post(payload):
    """La battle de ce post, si cette réaction rapporte de l'aura à son auteur (sinon None)."""
    battle = battles.get(payload.channel_id)
    if battle is None or payload.message_id not in battle.auteurs:
        return None
    if payload.user_id in (battle.auteurs[payload.message_id], client.user.id):
        return None  # réagir à son propre post ne compte pas, ni le 💥 de NBot
    return battle


@client.event
async def on_raw_reaction_add(payload):
    if not en_ligne(payload.guild_id) or (payload.member is not None and payload.member.bot):
        return
    battle = battles.get(payload.channel_id)
    if battle is not None and payload.message_id == battle.message_defi:  # un défié accepte le duel
        # (on enlève le caractère invisible ️ que Discord ajoute parfois à ⚔️)
        if str(payload.emoji).replace("️", "") == "⚔" and payload.user_id in battle.attendus:
            battle.attendus.discard(payload.user_id)
            if not battle.attendus:
                battle.tous_prets.set()
        return
    battle = battle_du_post(payload)
    if battle is not None:
        qui = battle.reactions.setdefault(payload.message_id, {})
        qui[payload.user_id] = qui.get(payload.user_id, 0) + 1


@client.event
async def on_raw_reaction_remove(payload):
    if not en_ligne(payload.guild_id):
        return
    battle = battle_du_post(payload)
    if battle is not None:
        qui = battle.reactions.get(payload.message_id, {})
        if qui.get(payload.user_id, 0) > 1:
            qui[payload.user_id] -= 1
        else:
            qui.pop(payload.user_id, None)


# ── Carte d'aura (/aura) ─────────────────────────────────────────────────

def rang_texte(rang):
    """1 → « 🥇 1er », 4 → « 4e »."""
    return f"{MEDAILLES.get(rang, '')} {rang}{'er' if rang == 1 else 'e'}".strip()


def nombre(n):
    """12345 → « 12 345 »."""
    return f"{n:,}".replace(",", " ")  # espace fine insécable : le nombre n'est jamais coupé


def carte_aura(membre, donnees):
    """La carte d'aura d'un membre : légende, aura et rang de la saison, victoires, défis du jour
    gagnés et palmarès."""
    moi = str(membre.id)
    lignes = []
    legende = etat.roles.get(ROLE_LEGENDE)
    if legende is not None and legende in membre.roles:
        lignes.append(f"**{ROLE_LEGENDE}**")
    saison = f"Saison de {nom_saison(donnees['saison'])}" if SAISONS else "Classement"
    scores = donnees["scores"]
    score = scores.get(moi)
    if score and score["aura"] > 0:
        rang = 1 + sum(1 for autre in scores.values() if autre["aura"] > score["aura"])  # ex aequo = même rang
        details = [rang_texte(rang), f"**{nombre(score['aura'])}** aura"]
        victoires, defis = score.get("victoires", 0), score.get("defis", 0)
        if victoires:
            details.append(f"{victoires} victoire{'s' if victoires > 1 else ''}")
        if defis:
            details.append(f"{defis} défi{'s' if defis > 1 else ''} du jour")
        lignes.append(f"🏆 {saison} : " + " · ".join(details))
    else:
        lignes.append(f"🏆 {saison} : pas encore d'aura")
    podiums = []
    for finie in reversed(donnees["palmares"]):  # du plus récent au plus ancien
        for membre_id, aura in finie["podium"]:
            if membre_id == moi:
                rang = 1 + sum(1 for _, autre in finie["podium"] if autre > aura)
                podiums.append(f"{MEDAILLES.get(rang, '🏅')} {nom_saison(finie['saison'])}")
    if podiums:
        lignes.append("🏅 Palmarès : " + " · ".join(podiums[:6]))
    carte = discord.Embed(title=f"✨ Carte d'aura de {membre.display_name}", description="\n".join(lignes),
                          colour=0x1ABC9C)
    carte.set_thumbnail(url=membre.display_avatar.url)
    return carte


@arbre.command(name="aura", description="Ta carte d'aura (ou celle de quelqu'un) : aura, rang, victoires, palmarès")
@discord.app_commands.describe(membre="De qui voir la carte (la tienne si tu laisses vide)")
async def commande_aura(interaction: discord.Interaction, membre: Optional[discord.Member] = None):
    if not etat.pret:
        await interaction.response.send_message("NBot démarre, réessaie dans quelques secondes.", ephemeral=True)
        return
    membre = membre or interaction.user
    if membre.bot:
        await interaction.response.send_message("🤖 Les bots n'ont pas d'aura (enfin… presque).", ephemeral=True)
        return
    arene = salon_de(SALON_BATTLE)
    publique = arene is not None and interaction.channel_id == arene.id  # ailleurs, toi seul la vois
    await interaction.response.send_message(embed=carte_aura(membre, charger_classement()), ephemeral=not publique)


# ── Défi du jour ─────────────────────────────────────────────────────────

def texte_defi(theme):
    return (f"🎯 **Défi du jour** : {theme}\n\n"
            "Réponds à ce message (clic droit ou appui long → Répondre) avec ta photo, ton GIF ou ton "
            f"autocollant, et réagis aux réponses que tu préfères. Demain à {DEFI_JOUR_HEURE}h, la réponse qui a "
            f"des réactions du plus de monde gagne **+{DEFI_JOUR_BONUS} aura** au classement ! "
            "(Réagir à sa propre réponse ne compte pas.)")


async def reponses_au_defi(arene, defi_id):
    """{id de l'auteur: (nombre de personnes qui ont réagi, message)} : la meilleure réponse de chacun
    au défi (photo, GIF ou autocollant). Ni l'auteur ni les bots ne comptent parmi ceux qui réagissent.
    Tout est relu dans l'historique : rien n'est perdu si NBot a redémarré entre-temps."""
    meilleures = {}
    async for message in arene.history(limit=5000, after=discord.Object(id=defi_id)):
        reference = message.reference
        if message.author.bot or reference is None or reference.message_id != defi_id:
            continue
        photos, gifs, autocollants, _ = medias(message)
        if photos + gifs + autocollants == 0:
            continue
        qui = set()
        for reaction in message.reactions:
            async for personne in reaction.users():
                if not personne.bot and personne.id != message.author.id:
                    qui.add(personne.id)
        if len(qui) > meilleures.get(message.author.id, (-1, None))[0]:
            meilleures[message.author.id] = (len(qui), message)
    return meilleures


async def terminer_defi_du_jour(arene, defi):
    """Le défi d'avant est fini : bonus d'aura à la meilleure réponse (ex aequo compris), annonce.
    Renvoie False si le résultat n'a pas pu être enregistré (nouvel essai une minute plus tard)."""
    reponses = await reponses_au_defi(arene, defi["message"])
    meilleur = max((n for n, _ in reponses.values()), default=0)
    gagnants = [(membre_id, message) for membre_id, (n, message) in reponses.items() if meilleur and n == meilleur]
    await changer_de_saison_si_besoin(etat.guild, etat.roles, etat.salons)  # le mois a pu changer
    donnees = charger_classement()
    for membre_id, _ in gagnants:
        score = donnees["scores"].setdefault(str(membre_id), {"aura": 0, "victoires": 0})
        score["aura"] += DEFI_JOUR_BONUS
        score["defis"] = score.get("defis", 0) + 1
    donnees.pop("defi_jour", None)  # terminé : il ne sera jamais compté deux fois
    try:
        sauver_classement(donnees)
    except OSError as erreur:
        print(f"⚠️ résultat du défi du jour pas enregistré dans aura.json : {erreur}")
        return False
    theme = defi.get("theme", "")
    if gagnants:
        noms = " et ".join(f"<@{membre_id}>" for membre_id, _ in gagnants)
        seul = len(gagnants) == 1
        personnes = f"{meilleur} personne{'s' if meilleur > 1 else ''} {'ont' if meilleur > 1 else 'a'} réagi"
        liens = " ".join(message.jump_url for _, message in gagnants)
        fin = (f"🏁 **Fin du défi du jour** « {theme} »\n🏆 {noms} {'gagne' if seul else 'gagnent'} "
               f"**+{DEFI_JOUR_BONUS} aura**{'' if seul else ' chacun'} ({personnes}) ! {liens}")
    else:
        fin = f"🏁 **Fin du défi du jour** « {theme} » : aucune réponse n'a eu de réaction, pas de gagnant cette fois."
    try:
        await arene.send(fin, allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=True))
    except discord.HTTPException:
        pass
    if gagnants:
        await afficher_classement(donnees)
        await synchroniser_legende(etat.guild, etat.roles, donnees)
    return True


async def gerer_defi_du_jour():
    """Chaque jour à DEFI_JOUR_HEURE : termine le défi d'avant et en lance un nouveau. Vérifié chaque
    minute : si NBot était éteint à l'heure dite, il rattrape dès son retour."""
    arene = salon_de(SALON_BATTLE)
    heure = maintenant()
    aujourd_hui = heure.date().isoformat()
    if (not DEFI_DU_JOUR or not THEMES_DEFI_JOUR or arene is None or heure.hour < DEFI_JOUR_HEURE
            or etat.defi_lance == aujourd_hui):
        return
    defi = charger_classement().get("defi_jour")
    if defi and defi.get("jour") == aujourd_hui:
        etat.defi_lance = aujourd_hui  # déjà lancé (avant un redémarrage)
        return
    if defi and not await terminer_defi_du_jour(arene, defi):
        return
    recents = charger_classement().get("themes_recents", [])
    theme = random.choice([t for t in THEMES_DEFI_JOUR if t not in recents] or THEMES_DEFI_JOUR)
    try:
        message = await arene.send(texte_defi(theme), allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException as erreur:
        print(f"⚠️ défi du jour pas posté : {erreur}")
        return
    etat.defi_lance = aujourd_hui  # même si aura.json ne s'enregistre pas, pas de 2e défi aujourd'hui
    donnees = charger_classement()
    donnees["defi_jour"] = {"jour": aujourd_hui, "message": message.id, "theme": theme}
    garde = min(10, len(THEMES_DEFI_JOUR) - 1)  # thèmes qu'on évite de reprendre tout de suite
    donnees["themes_recents"] = (recents + [theme])[-garde:] if garde > 0 else []
    sauver_classement(donnees)


# ── Anniversaires ────────────────────────────────────────────────────────

def date_anniversaire(code):
    """« 03-01 » → « 1er mars »."""
    mois, jour = (int(x) for x in code.split("-"))
    return f"{'1er' if jour == 1 else jour} {MOIS[mois - 1]}"


async def souhaiter_anniversaires():
    """Chaque jour à ANNIV_HEURE, une seule fois : NBot souhaite les anniversaires du jour."""
    salon = salon_de(SALON_ANNIVERSAIRES)
    heure = maintenant()
    aujourd_hui = heure.date().isoformat()
    if salon is None or heure.hour < ANNIV_HEURE or etat.anniversaires_faits == aujourd_hui:
        return
    donnees = charger_classement()
    if donnees.get("anniversaires_fetes") == aujourd_hui:  # déjà fait (avant un redémarrage)
        etat.anniversaires_faits = aujourd_hui
        return
    jours = {heure.strftime("%m-%d")}
    if heure.month == 2 and heure.day == 28 and not calendar.isleap(heure.year):
        jours.add("02-29")  # né un 29 février : fêté le 28 les autres années
    fetes = []
    for membre_id, code in donnees.get("anniversaires", {}).items():
        membre = etat.guild.get_member(int(membre_id))
        if code in jours and membre is not None:  # None : parti du serveur
            fetes.append(membre)
    if fetes:
        noms = " et ".join(m.mention for m in fetes)
        try:
            await salon.send(f"🎂 **Joyeux anniversaire** {noms} ! Tout le serveur "
                             f"{'te' if len(fetes) == 1 else 'vous'} souhaite une journée pleine d'aura 🗿🎉",
                             allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=fetes))
        except discord.HTTPException as erreur:
            print(f"⚠️ anniversaire pas souhaité : {erreur}")
            return  # nouvel essai dans une minute
    etat.anniversaires_faits = aujourd_hui
    donnees = charger_classement()
    donnees["anniversaires_fetes"] = aujourd_hui
    sauver_classement(donnees)


# ── Mot du matin ─────────────────────────────────────────────────────────

def ordre_du_tour(tour):
    """Toutes les phrases et citations, dans l'ordre mélangé (toujours le même) d'un tour."""
    tout = [(p, None) for p in PHRASES_MATIN] + list(CITATIONS_MATIN)
    random.Random(f"matin-{tour}").shuffle(tout)
    return tout


def mot_du_jour(jour):
    """La phrase (ou la citation) d'une date : toutes passent dans un ordre mélangé, une par jour,
    avant de revenir. Elle ne dépend que de la date : rien à enregistrer pour savoir laquelle."""
    tour, rang = divmod(jour.toordinal(), len(PHRASES_MATIN) + len(CITATIONS_MATIN))
    ordre = ordre_du_tour(tour)
    if len(ordre) > 2 and ordre[0] == ordre_du_tour(tour - 1)[-1]:
        ordre[0], ordre[1] = ordre[1], ordre[0]  # entre deux tours : jamais deux fois de suite la même
    return ordre[rang]


def texte_matin(jour, membre=None):
    """Le message du matin : un titre façon « Bon courage pour cette journée ! », la phrase, puis
    (s'il y en a un) le membre du jour : « ✨ @X est incroyable ! »."""
    saluts = SALUTS_MATIN or ["Bon courage pour cette journée !"]
    phrase, auteur = mot_du_jour(jour)
    texte = f"☀️ **{saluts[jour.toordinal() % len(saluts)]}**\n\n> {phrase}"
    texte += f"\n> — *{auteur}*" if auteur else ""
    if membre is not None:
        compliments = COMPLIMENTS_MATIN or ["{membre} est incroyable !"]
        compliment = compliments[jour.toordinal() % len(compliments)]
        compliment = (compliment.replace("{membre}", membre.mention) if "{membre}" in compliment
                      else f"{membre.mention} {compliment}")
        texte += f"\n\n✨ {compliment}"
    return texte


def choisir_membre_du_jour(salon, deja):
    """Un membre au hasard parmi ceux qui voient le salon (pas les bots, ni les nouveaux qui n'ont
    pas encore accepté les règles). deja = les ids déjà tagués dans ce tour : tout le monde passe
    avant que quelqu'un revienne, et jamais deux jours de suite la même personne.
    Renvoie (membre ou None, ids du tour en cours)."""
    membres = [m for m in (etat.guild.members if etat.guild else [])
               if not m.bot and not getattr(m, "pending", False) and salon.permissions_for(m).view_channel]
    if not membres:
        return None, deja
    restants = [m for m in membres if m.id not in deja]
    if not restants:  # tout le monde est passé : nouveau tour
        dernier = deja[-1] if deja else None
        deja = []
        restants = [m for m in membres if m.id != dernier] or membres
    return random.choice(restants), deja


async def poster_mot_du_matin():
    """Chaque jour à MATIN_HEURE, une seule fois : le mot du matin dans #☀️・happiness (sans ping).
    Rattrapé au retour de NBot s'il était éteint, mais seulement avant midi."""
    salon = salon_de(SALON_MATIN)
    heure = maintenant()
    aujourd_hui = heure.date().isoformat()
    if (not MOT_DU_MATIN or not (PHRASES_MATIN or CITATIONS_MATIN) or salon is None
            or not MATIN_HEURE <= heure.hour < max(12, MATIN_HEURE + 1) or etat.matin_fait == aujourd_hui):
        return
    donnees = charger_classement()
    if donnees.get("matin_fait") == aujourd_hui:  # déjà fait (avant un redémarrage)
        etat.matin_fait = aujourd_hui
        return
    membre, deja = None, []
    if MEMBRE_DU_JOUR:
        deja = donnees.get("matin_tagues")
        deja = [i for i in deja if isinstance(i, int)] if isinstance(deja, list) else []
        membre, deja = choisir_membre_du_jour(salon, deja)
    mentions = (discord.AllowedMentions(everyone=False, roles=False, users=[membre], replied_user=False)
                if membre is not None else discord.AllowedMentions.none())  # ne tague que lui
    try:
        await salon.send(texte_matin(heure.date(), membre), allowed_mentions=mentions,
                         silent=MATIN_SILENCIEUX)
    except discord.HTTPException as erreur:
        print(f"⚠️ mot du matin pas posté : {erreur}")
        return  # nouvel essai dans une minute
    etat.matin_fait = aujourd_hui
    donnees = charger_classement()
    donnees["matin_fait"] = aujourd_hui
    if membre is not None:
        donnees["matin_tagues"] = deja + [membre.id]
    sauver_classement(donnees)


# ── Concours de temps de jeu ─────────────────────────────────────────────

MEDAILLES = {1: "🥇", 2: "🥈", 3: "🥉"}
RELEVE_MAX = 180  # secondes : au-delà, NBot était éteint ou bloqué, ce trou ne compte pas


def jeu_en_cours(membre):
    """Le jeu auquel joue le membre (ce que Discord affiche « Joue à … »), sinon None."""
    for activite in getattr(membre, "activities", None) or ():
        if getattr(activite, "type", None) == discord.ActivityType.playing and getattr(activite, "name", None):
            return activite.name
    return None


def periode_de(heure):
    """« 2026-12-29 » : le concours en cours, du 29 décembre à TEMPS_DE_JEU_HEURE jusqu'au
    lendemain à la même heure."""
    debut = heure.date()
    if heure.hour < TEMPS_DE_JEU_HEURE:
        debut -= datetime.timedelta(days=1)
    return debut.isoformat()


def jour_et_mois(date):
    return f"{'1er' if date.day == 1 else date.day} {MOIS[date.month - 1]}"


def texte_periode(code):
    """« 2026-12-29 » → « du 29 décembre 18 h au 30 décembre 18 h »."""
    try:
        debut = datetime.date.fromisoformat(code)
    except (TypeError, ValueError):
        return "du jour"
    fin = debut + datetime.timedelta(days=1)
    return f"du {jour_et_mois(debut)} {TEMPS_DE_JEU_HEURE} h au {jour_et_mois(fin)} {TEMPS_DE_JEU_HEURE} h"


def prochain_podium():
    """« aujourd'hui à 18 h » ou « demain à 18 h » : la fin du concours en cours."""
    heure = maintenant()
    fin = datetime.date.fromisoformat(periode_de(heure)) + datetime.timedelta(days=1)
    jour = "aujourd'hui" if fin == heure.date() else "demain"
    return f"{jour} à {TEMPS_DE_JEU_HEURE} h"


def duree_lisible(secondes):
    """79 h 30 min, 1 h 05 min, 2 h, 45 min."""
    heures, minutes = divmod(int(secondes) // 60, 60)
    if heures and minutes:
        return f"{heures} h {minutes:02d} min"
    return f"{heures} h" if heures else f"{minutes} min"


def nombre_de_jeux(n):
    return "1 jeu" if n == 1 else f"{n} jeux différents"


def donnees_temps_de_jeu(donnees, periode):
    """Le concours enregistré dans aura.json (ou un concours vide pour cette période). Un concours
    de l'ancienne formule (à la semaine, déc. 2026) devient celui de la veille : son podium est
    annoncé tout de suite, puis tout repart à zéro."""
    tdj = donnees.get("temps_de_jeu")
    if not isinstance(tdj, dict) or not isinstance(tdj.get("joueurs"), dict):
        return {"periode": periode, "joueurs": {}}
    if isinstance(tdj.get("periode"), str) and tdj["periode"]:
        return tdj
    if tdj.get("semaine"):
        veille = datetime.date.fromisoformat(periode) - datetime.timedelta(days=1)
        return {"periode": veille.isoformat(), "joueurs": tdj["joueurs"]}
    return {"periode": periode, "joueurs": {}}


def exclus_du_concours(donnees):
    exclus = donnees.get("temps_de_jeu_exclus")
    return {i for i in exclus if isinstance(i, int)} if isinstance(exclus, list) else set()


def classement_temps_de_jeu(tdj, exclus=()):
    """[(membre, secondes, nombre de jeux)], du plus long au plus court : seulement ceux encore
    sur le serveur, pas retirés du concours, et avec au moins une minute de jeu."""
    lignes = []
    for id_, fiche in tdj.get("joueurs", {}).items():
        if not str(id_).isdigit() or not isinstance(fiche, dict) or int(id_) in exclus:
            continue
        membre = etat.guild.get_member(int(id_)) if etat.guild else None
        secondes = fiche.get("secondes", 0)
        if membre is None or not isinstance(secondes, (int, float)) or secondes < 60:
            continue
        lignes.append((membre, secondes, len(fiche.get("jeux") or {})))
    lignes.sort(key=lambda ligne: -ligne[1])
    return lignes


def texte_podium_jeu(tdj, lignes):
    """L'annonce de TEMPS_DE_JEU_HEURE : le gagnant et le podium du concours qui vient de finir."""
    (gagnant, secondes, jeux), suivants = lignes[0], lignes[1:max(1, TEMPS_DE_JEU_PODIUM)]
    texte = (f"🎮 **Concours de temps de jeu : les résultats du jour !**\n*({texte_periode(tdj['periode'])})*\n\n"
             f"🏆 {gagnant.mention} gagne avec **{duree_lisible(secondes)}** de jeu ({nombre_de_jeux(jeux)}) !")
    for rang, (membre, secondes, jeux) in enumerate(suivants, 2):
        texte += f"\n{MEDAILLES.get(rang, f'{rang}.')} {membre.mention} : {duree_lisible(secondes)} ({nombre_de_jeux(jeux)})"
    return texte + (f"\n\nUn nouveau classement commence, résultats {prochain_podium()} ! "
                    "Tape /temps-de-jeu pour voir qui est en tête.")


async def annoncer_temps_de_jeu(tdj, exclus):
    """Annonce le podium d'un concours fini (sans ping). False si Discord n'a pas répondu :
    on réessaiera dans une minute. Personne n'a joué, ou pas de salon : rien à annoncer, True."""
    salon = salon_de(SALON_TEMPS_DE_JEU)
    lignes = classement_temps_de_jeu(tdj, exclus)
    if salon is None or not lignes:
        return True
    try:
        await salon.send(texte_podium_jeu(tdj, lignes), allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException as erreur:
        print(f"⚠️ podium du temps de jeu pas posté : {erreur}")
        return False
    return True


async def compter_temps_de_jeu():
    """Chaque minute : ajoute le temps écoulé à chaque membre en train de jouer. À
    TEMPS_DE_JEU_HEURE, annonce d'abord le podium du concours qui vient de finir."""
    if not TEMPS_DE_JEU or not intents.presences or etat.guild is None:
        return
    heure = maintenant()
    periode = periode_de(heure)
    donnees = charger_classement()
    tdj = donnees_temps_de_jeu(donnees, periode)
    if tdj["periode"] != periode:  # le concours est fini : podium, puis on repart de zéro
        if not await annoncer_temps_de_jeu(tdj, exclus_du_concours(donnees)):
            return
        donnees = charger_classement()  # relu : il a pu changer pendant l'envoi
        donnees["temps_de_jeu"] = {"periode": periode, "joueurs": {}}
        sauver_classement(donnees)
        etat.releve_jeux = heure
        return
    precedent, etat.releve_jeux = etat.releve_jeux, heure
    if precedent is None:
        return
    ecart = round((heure - precedent).total_seconds())
    if not 0 < ecart <= RELEVE_MAX:
        return
    exclus = exclus_du_concours(donnees)
    compte = False
    for membre in etat.guild.members:
        jeu = None if membre.bot or membre.id in exclus else jeu_en_cours(membre)
        if jeu is None:
            continue
        fiche = tdj["joueurs"].setdefault(str(membre.id), {"secondes": 0, "jeux": {}})
        fiche["secondes"] = fiche.get("secondes", 0) + ecart
        fiche.setdefault("jeux", {})[jeu] = fiche["jeux"].get(jeu, 0) + ecart
        compte = True
    if compte:
        donnees["temps_de_jeu"] = tdj
        sauver_classement(donnees)


CHOIX_PARTICIPER = [discord.app_commands.Choice(name="oui", value="oui"),
                    discord.app_commands.Choice(name="non", value="non")]


@arbre.command(name="temps-de-jeu",
               description=f"Le concours de temps de jeu du jour : qui a le plus joué depuis {TEMPS_DE_JEU_HEURE} h ?")
@discord.app_commands.describe(participer="« non » pour te retirer du concours, « oui » pour y revenir")
@discord.app_commands.choices(participer=CHOIX_PARTICIPER)
async def commande_temps_de_jeu(interaction: discord.Interaction, participer: Optional[str] = None):
    if not etat.pret:
        await interaction.response.send_message("NBot démarre, réessaie dans quelques secondes.", ephemeral=True)
        return
    if not TEMPS_DE_JEU or not intents.presences:
        await interaction.response.send_message(
            "⏸️ Le concours de temps de jeu est en pause : NBot ne voit pas encore à quoi jouent les "
            "membres (option « Presence Intent » à activer par Nactimel).", ephemeral=True)
        return
    moi = interaction.user.id
    donnees = charger_classement()
    tdj = donnees_temps_de_jeu(donnees, periode_de(maintenant()))
    exclus = exclus_du_concours(donnees)
    choix = getattr(participer, "value", participer)
    if choix in ("oui", "non"):
        if choix == "non":
            exclus.add(moi)
            tdj["joueurs"].pop(str(moi), None)
            reponse = ("👋 Tu ne participes plus au concours : ton temps de jeu n'est plus compté. "
                       "Pour revenir : /temps-de-jeu participer:oui")
        else:
            exclus.discard(moi)
            reponse = "🎮 C'est noté, tu participes au concours de temps de jeu !"
        donnees["temps_de_jeu"], donnees["temps_de_jeu_exclus"] = tdj, sorted(exclus)
        sauver_classement(donnees)
        await interaction.response.send_message(reponse, ephemeral=True)
        return
    lignes = classement_temps_de_jeu(tdj, exclus)
    texte = f"🎮 **Temps de jeu {texte_periode(tdj['periode'])}**\n"
    if not lignes:
        texte += "\nPersonne n'a encore joué (NBot compte ce que Discord affiche « Joue à … »)."
    for rang, (membre, secondes, jeux) in enumerate(lignes[:10], 1):
        texte += f"\n{MEDAILLES.get(rang, f'{rang}.')} {membre.mention} : {duree_lisible(secondes)} ({nombre_de_jeux(jeux)})"
    mon_rang = next((rang for rang, ligne in enumerate(lignes, 1) if ligne[0].id == moi), None)
    if moi in exclus:
        texte += "\n\nTu ne participes pas au concours. Pour revenir : /temps-de-jeu participer:oui"
    elif mon_rang:
        texte += (f"\n\nToi : {'1er' if mon_rang == 1 else f'{mon_rang}e'} avec "
                  f"{duree_lisible(lignes[mon_rang - 1][1])}.")
    else:
        texte += (f"\n\nToi : pas encore de temps de jeu depuis {TEMPS_DE_JEU_HEURE} h. NBot ne le voit que si ton "
                  "activité est partagée (Paramètres → Confidentialité de l'activité).")
    salon = salon_de(SALON_TEMPS_DE_JEU)
    texte += f"\nLe podium sera annoncé {prochain_podium()} dans {salon.mention if salon else '#' + SALON_TEMPS_DE_JEU}."
    await interaction.response.send_message(texte, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())


groupe_anniversaire = discord.app_commands.Group(name="anniversaire",
                                                 description="Enregistre ton anniversaire : NBot te le souhaitera")
CHOIX_MOIS = [discord.app_commands.Choice(name=nom, value=numero) for numero, nom in enumerate(MOIS, 1)]


@groupe_anniversaire.command(name="ajouter", description="Enregistre ton jour et ton mois d'anniversaire (jamais l'année)")
@discord.app_commands.describe(jour="Le jour (1 à 31)", mois="Le mois")
@discord.app_commands.choices(mois=CHOIX_MOIS)
async def anniversaire_ajouter(interaction: discord.Interaction, jour: discord.app_commands.Range[int, 1, 31],
                               mois: discord.app_commands.Choice[int]):
    try:
        datetime.date(2024, mois.value, jour)  # 2024 est bissextile : le 29 février existe
    except ValueError:
        await interaction.response.send_message(f"😅 Le {jour} {mois.name} n'existe pas !", ephemeral=True)
        return
    code = f"{mois.value:02d}-{jour:02d}"
    donnees = charger_classement()
    donnees.setdefault("anniversaires", {})[str(interaction.user.id)] = code
    try:
        sauver_classement(donnees)
    except OSError:
        await interaction.response.send_message("⚠️ Impossible de l'enregistrer, réessaie plus tard.", ephemeral=True)
        return
    salon = salon_de(SALON_ANNIVERSAIRES)
    ou = f" dans {salon.mention}" if salon is not None else ""
    await interaction.response.send_message(f"🎂 C'est noté : le {date_anniversaire(code)} ! NBot te le "
                                            f"souhaitera{ou} ce jour-là.", ephemeral=True)


@groupe_anniversaire.command(name="retirer", description="NBot oublie ton anniversaire")
async def anniversaire_retirer(interaction: discord.Interaction):
    donnees = charger_classement()
    if donnees.get("anniversaires", {}).pop(str(interaction.user.id), None) is None:
        await interaction.response.send_message("Tu n'avais pas enregistré d'anniversaire.", ephemeral=True)
        return
    try:
        sauver_classement(donnees)
    except OSError:
        await interaction.response.send_message("⚠️ Impossible de l'enregistrer, réessaie plus tard.", ephemeral=True)
        return
    await interaction.response.send_message("🗑️ C'est fait : NBot a oublié ton anniversaire.", ephemeral=True)


arbre.add_command(groupe_anniversaire)


# ── Chercher des joueurs (/lfg) ──────────────────────────────────────────

derniers_lfg = {}  # id du membre → moment (monotonic) de sa dernière recherche
MENTION = re.compile(r"<@!?(\d+)>")
COMPTE_EQUIPE = re.compile(r"\((\d+)/(\d+)\)")


def section_de(salon_id):
    """Le nom (dans la config) de la catégorie d'un salon de la config, sinon None."""
    for salon, categorie, _ in etat.salons.values():
        if salon.id == salon_id:
            return categorie["nom"]
    return None


def texte_refuse(texte_tape):
    """Un texte tapé dans une commande et reposté par NBot (AutoMod ne vérifie pas les messages des
    bots) : pas de lien, d'invitation, de site -18 ni de @everyone / @here."""
    bas = (texte_tape or "").lower()
    return (LIEN.search(bas) is not None or "discord.gg" in bas or "@everyone" in bas or "@here" in bas
            or any(site in bas for site in SITES_18))


def champ_equipe(equipe, places):
    """(titre, contenu) du champ « Équipe » : NBot y relit les joueurs à chaque clic."""
    titre = "✅ Équipe complète" if len(equipe) >= places else "👥 Équipe"
    return f"{titre} ({len(equipe)}/{places})", "\n".join(f"<@{joueur}>" for joueur in equipe)


def vue_lfg(fermee=False):
    """Le bouton « Je viens ». Son custom_id ne change jamais : NBot le reconnaît même après un
    redémarrage (client.add_view au démarrage). À créer dans une fonction async seulement."""
    vue = discord.ui.View(timeout=None)
    bouton = discord.ui.Button(label="Je viens", emoji="✋", style=discord.ButtonStyle.success,
                               custom_id="nbot:lfg", disabled=fermee)
    bouton.callback = clic_je_viens
    vue.add_item(bouton)
    return vue


@arbre.command(name="lfg", description="Cherche des joueurs pour une game : NBot poste ta recherche avec un bouton")
@discord.app_commands.describe(jeu="Le jeu (ex : LoL, Valorant, Minecraft)", joueurs="Combien de joueurs il te manque",
                               quand="Quand ? (facultatif, ex : ce soir 21h)")
async def commande_lfg(interaction: discord.Interaction, jeu: discord.app_commands.Range[str, 1, 40],
                       joueurs: discord.app_commands.Range[int, 1, 9],
                       quand: Optional[discord.app_commands.Range[str, 1, 40]] = None):
    if not etat.pret:
        await interaction.response.send_message("NBot démarre, réessaie dans quelques secondes.", ephemeral=True)
        return
    if section_de(interaction.channel_id) != CATEGORIE_GAMING:
        await interaction.response.send_message("🎮 /lfg, c'est dans les salons de la section Gaming !", ephemeral=True)
        return
    if texte_refuse(jeu) or texte_refuse(quand):
        await interaction.response.send_message("Pas de lien ni de @everyone dans une recherche 😉", ephemeral=True)
        return
    reste = LFG_ATTENTE - (monotonic() - derniers_lfg.get(interaction.user.id, float("-inf")))
    if reste > 0:
        await interaction.response.send_message(f"⏳ Attends encore {math.ceil(reste)} s avant une nouvelle recherche.",
                                                ephemeral=True)
        return
    derniers_lfg[interaction.user.id] = monotonic()
    description = f"{interaction.user.mention} cherche **{joueurs}** joueur{'s' if joueurs > 1 else ''}"
    if quand:
        description += f"\n🕒 {quand}"
    carte = discord.Embed(title=f"🎮 {jeu}", description=description, colour=0x9B59B6)
    titre, joueurs_la = champ_equipe([interaction.user.id], joueurs + 1)
    carte.add_field(name=titre, value=joueurs_la, inline=False)
    carte.set_footer(text=f"Clique sur « Je viens » pour rejoindre (re-clique pour te retirer) · ouvert {LFG_DUREE} h")
    await interaction.response.send_message(embed=carte, view=vue_lfg(), allowed_mentions=discord.AllowedMentions.none())


async def clic_je_viens(interaction):
    """Clic sur « Je viens » : rejoindre ou quitter l'équipe. L'équipe est relue dans le message
    lui-même : rien à enregistrer, et ça marche encore après un redémarrage."""
    message = interaction.message
    carte = message.embeds[0] if message is not None and message.embeds else None
    compte = COMPTE_EQUIPE.search(carte.fields[0].name) if carte is not None and carte.fields else None
    if compte is None:
        await interaction.response.send_message("Cette recherche n'est plus valable.", ephemeral=True)
        return
    if discord.utils.utcnow() - message.created_at > datetime.timedelta(hours=LFG_DUREE):
        await interaction.response.edit_message(view=vue_lfg(fermee=True))  # le bouton se grise
        await interaction.followup.send("⌛ Cette recherche est terminée.", ephemeral=True)
        return
    places = int(compte.group(2))
    equipe = [int(joueur) for joueur in MENTION.findall(carte.fields[0].value)]
    qui = interaction.user.id
    if equipe and qui == equipe[0]:
        await interaction.response.send_message(f"😉 C'est ta recherche ! Elle reste ouverte {LFG_DUREE} h.",
                                                ephemeral=True)
        return
    if qui in equipe:
        equipe.remove(qui)
    elif len(equipe) >= places:
        await interaction.response.send_message("C'est complet, désolé !", ephemeral=True)
        return
    else:
        equipe.append(qui)
    titre, joueurs_la = champ_equipe(equipe, places)
    carte.set_field_at(0, name=titre, value=joueurs_la, inline=False)
    carte.colour = 0x2ECC71 if len(equipe) >= places else 0x9B59B6
    await interaction.response.edit_message(embed=carte)
    if len(equipe) >= places and qui in equipe:  # le dernier joueur vient d'arriver : on prévient l'équipe
        await message.reply("🎮 Équipe complète : " + " ".join(f"<@{joueur}>" for joueur in equipe) + ", bonne game !",
                            allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=True))


# ── Veille (chaque minute) et passage en ligne ───────────────────────────

async def tour_de_veille():
    """Ce que NBot vérifie chaque minute : saison, défi du jour, anniversaires, mot du matin, temps
    de jeu. Un souci dans l'un n'empêche pas les autres."""
    for tache in (lambda: changer_de_saison_si_besoin(etat.guild, etat.roles, etat.salons),
                  gerer_defi_du_jour, souhaiter_anniversaires, poster_mot_du_matin, compter_temps_de_jeu):
        try:
            await tache()
        except Exception:
            traceback.print_exc()


async def veiller():
    """Tourne en fond tant que NBot est en ligne."""
    while True:
        await asyncio.sleep(60)
        await tour_de_veille()


async def passer_en_ligne(guild, roles, salons, postes):
    """Après la configuration, si NBot reste allumé : commandes, boutons, veille."""
    etat.guild, etat.roles, etat.salons = guild, roles, salons
    etat.msg_classement = postes.get(SALON_CLASSEMENT)
    etat.pret = True
    await synchroniser_commandes(guild)
    client.add_view(vue_lfg())  # les boutons « Je viens » déjà postés marchent encore après un redémarrage
    etat.veille = asyncio.create_task(veiller())


# ── Historique dans #logs ────────────────────────────────────────────────

async def journal(texte_log):
    logs = salon_de(SALON_LOGS) if etat.pret else None
    if logs is not None:
        try:
            await logs.send(texte_log[:2000], allowed_mentions=discord.AllowedMentions.none())
        except discord.HTTPException:
            pass


def citer(contenu, limite=900):
    contenu = contenu or "(pas de texte)"
    if len(contenu) > limite:
        contenu = contenu[:limite] + "…"
    return "\n".join("> " + ligne for ligne in contenu.splitlines())


async def auteur_action(guild, action, cible_id, pas_par=None):
    """L'entrée du journal d'audit de Discord pour cette action (si elle date de moins de 15 s).
    pas_par : ignorer ce que cet utilisateur a fait (NBot lui-même, quand il vient de corriger)."""
    await asyncio.sleep(1.5)  # le temps que Discord l'enregistre
    try:
        async for entree in guild.audit_logs(limit=5, action=action):
            if (discord.utils.utcnow() - entree.created_at).total_seconds() > 15:
                break
            if getattr(entree.target, "id", None) == cible_id and getattr(entree.user, "id", None) != pas_par:
                return entree
    except discord.HTTPException:
        pass
    return None


def par(entree):
    if entree is None:
        return ""
    raison = f" ({entree.reason})" if entree.reason else ""
    return f" par {entree.user.mention}{raison}"


@client.event
async def on_raw_message_delete(payload):
    if not actif(payload.guild_id):
        return
    salon = etat.guild.get_channel(payload.channel_id)
    message = payload.cached_message
    if salon is None or salon == salon_de(SALON_LOGS) or (message is not None and message.author.bot):
        return
    if message is None:
        await journal(f"🗑️ Un message a été supprimé dans {salon.mention} "
                      "(envoyé avant le démarrage du bot : contenu inconnu)")
        return
    entree = await auteur_action(etat.guild, discord.AuditLogAction.message_delete, message.author.id)
    qui = par(entree) or " (sans doute par son auteur)"
    pieces = ("\n📎 " + ", ".join(a.filename for a in message.attachments)) if message.attachments else ""
    await journal(f"🗑️ Message de {message.author.mention} supprimé{qui} dans {salon.mention} :\n"
                  f"{citer(message.content)}{pieces}")


@client.event
async def on_raw_bulk_message_delete(payload):
    if actif(payload.guild_id):
        salon = etat.guild.get_channel(payload.channel_id)
        await journal(f"🗑️ {len(payload.message_ids)} messages supprimés d'un coup dans {salon.mention}")


@client.event
async def on_message_edit(avant, apres):
    if apres.guild is None or not actif(apres.guild.id) or apres.author.bot or avant.content == apres.content:
        return
    await journal(f"✏️ {apres.author.mention} a modifié un message dans {apres.channel.mention} "
                  f"({apres.jump_url}) :\n**Avant**\n{citer(avant.content, 800)}\n**Après**\n{citer(apres.content, 800)}")


@client.event
async def on_member_join(membre):
    if not actif(membre.guild.id):
        return
    jours = (discord.utils.utcnow() - membre.created_at).days
    alerte = " ⚠️ **compte très récent**" if jours < COMPTE_RECENT_JOURS else ""
    await journal(f"📥 {membre.mention} ({membre}) a rejoint le serveur, compte créé il y a {jours} jour(s){alerte}")


@client.event
async def on_raw_member_remove(payload):
    if not actif(payload.guild_id):
        return
    utilisateur = payload.user
    if await auteur_action(etat.guild, discord.AuditLogAction.ban, utilisateur.id):
        return  # déjà noté par on_member_ban
    entree = await auteur_action(etat.guild, discord.AuditLogAction.kick, utilisateur.id)
    if entree is not None:
        await journal(f"👢 {utilisateur.mention} ({utilisateur}) a été expulsé{par(entree)}")
    else:
        await journal(f"📤 {utilisateur.mention} ({utilisateur}) a quitté le serveur")


@client.event
async def on_member_ban(guild, utilisateur):
    if actif(guild.id):
        entree = await auteur_action(guild, discord.AuditLogAction.ban, utilisateur.id)
        await journal(f"🔨 {utilisateur.mention} ({utilisateur}) a été banni{par(entree)}")


@client.event
async def on_member_unban(guild, utilisateur):
    if actif(guild.id):
        entree = await auteur_action(guild, discord.AuditLogAction.unban, utilisateur.id)
        await journal(f"♻️ {utilisateur.mention} ({utilisateur}) a été débanni{par(entree)}")


@client.event
async def on_member_update(avant, apres):
    if not en_ligne(apres.guild.id):
        return
    legende = etat.roles.get(ROLE_LEGENDE)
    if legende is not None and (legende in avant.roles) != (legende in apres.roles):
        # quelqu'un a donné ou retiré le rôle à la main : seul NBot décide qui l'a, il remet en ordre
        await synchroniser_legende(apres.guild, etat.roles, charger_classement())
    if not actif(apres.guild.id):
        return
    ajoutes = [r for r in apres.roles if r not in avant.roles]
    retires = [r for r in avant.roles if r not in apres.roles]
    if ajoutes or retires:
        entree = await auteur_action(apres.guild, discord.AuditLogAction.member_role_update, apres.id)
        changements = ", ".join([f"+{r.name}" for r in ajoutes] + [f"−{r.name}" for r in retires])
        alerte = "🚨 " if any(r.permissions.administrator for r in ajoutes) else ""
        await journal(f"{alerte}🎭 {apres.mention} : {changements}{par(entree)}")
    if avant.nick != apres.nick:
        await journal(f"🏷️ {apres.mention} a changé de pseudo : « {avant.nick or avant.name} » → "
                      f"« {apres.nick or apres.name} »")


def droits_voulus(role):
    """Les droits que la config donne à ce rôle (None si ce n'est pas un rôle de la config)."""
    if role.is_default():
        return DROITS_TOUT_LE_MONDE
    for cfg in ROLES:
        notre = etat.roles.get(cfg["nom"])
        if notre is not None and notre.id == role.id:
            return cfg.get("droits")
    return None


@client.event
async def on_guild_role_update(avant, apres):
    # Les Admins peuvent modifier les rôles sous le leur. Avant, le script ne remettait les droits
    # qu'au relancement ; NBot étant allumé 24h/24, il les remet aussitôt et prévient dans #logs.
    if not en_ligne(apres.guild.id):
        return
    voulus = droits_voulus(apres)
    if voulus is None or apres.permissions == voulus:
        return
    try:
        await apres.edit(permissions=voulus, reason="Droits remis comme dans la config de NBot")
        resultat = "remis comme dans la config"
    except discord.HTTPException:
        resultat = "et je n'arrive pas à les remettre !"
    entree = await auteur_action(apres.guild, discord.AuditLogAction.role_update, apres.id, pas_par=client.user.id)
    await journal(f"🚨 Droits du rôle « {apres.name} » modifiés{par(entree)} : {resultat}")


@client.event
async def on_guild_channel_create(salon):
    if actif(salon.guild.id):
        entree = await auteur_action(salon.guild, discord.AuditLogAction.channel_create, salon.id)
        await journal(f"📁 Salon « {salon.name} » créé{par(entree)}")


@client.event
async def on_guild_channel_delete(salon):
    if actif(salon.guild.id):
        entree = await auteur_action(salon.guild, discord.AuditLogAction.channel_delete, salon.id)
        await journal(f"📁 Salon « {salon.name} » supprimé{par(entree)}")


@client.event
async def on_guild_role_create(role):
    if actif(role.guild.id):
        entree = await auteur_action(role.guild, discord.AuditLogAction.role_create, role.id)
        await journal(f"🎨 Rôle « {role.name} » créé{par(entree)}")


@client.event
async def on_guild_role_delete(role):
    if actif(role.guild.id):
        entree = await auteur_action(role.guild, discord.AuditLogAction.role_delete, role.id)
        await journal(f"🎨 Rôle « {role.name} » supprimé{par(entree)}")


@client.event
async def on_invite_create(invite):
    if invite.guild is not None and actif(invite.guild.id):
        await journal(f"🔗 {invite.inviter.mention if invite.inviter else 'Quelqu’un'} a créé une invitation "
                      f"(code {invite.code})")


# ── Lancement ────────────────────────────────────────────────────────────

def rappeler_regles_a_accepter(guild):
    """Le Rules Screening ne se règle pas avec un bot : on explique comment l'activer à la main."""
    if "MEMBER_VERIFICATION_GATE_ENABLED" in guild.features:
        return
    print("\n📜 À FAIRE UNE SEULE FOIS : obliger les nouveaux à accepter les règles avant de parler")
    print("   Paramètres du serveur → Configuration de la sécurité (Safety Setup) → active « Les membres")
    print("   doivent accepter les règles avant de pouvoir parler ou envoyer des MP », puis ajoute ces")
    print("   règles une par une (copier-coller) et enregistre :")
    for i, regle in enumerate(REGLES, 1):
        print(f"     {i}. {regle}")


@client.event
async def on_ready():
    if etat.lance:  # reconnexion après une coupure : déjà configuré
        return
    etat.lance = True
    try:
        guild = discord.utils.get(client.guilds, name=NOM_SERVEUR)
        if guild is None and len(client.guilds) == 1:
            guild = client.guilds[0]  # le bot n'est que sur un serveur : c'est forcément le bon
        if guild is None:
            serveurs = ", ".join(g.name for g in client.guilds) or "aucun, invite-le d'abord"
            print(f"❌ Serveur « {NOM_SERVEUR} » introuvable. Le bot est sur : {serveurs}")
            await client.close()
            return
        if not guild.me.guild_permissions.administrator:
            print("❌ Le bot doit avoir la permission Administrateur (réinvite-le avec permissions=8).")
            await client.close()
            return

        print(f"Connecté en tant que {client.user} sur « {guild.name} »")
        roles = await appliquer_roles(guild)
        await ordonner_roles(guild, roles)
        geres, salons = await appliquer_salons(guild, roles)
        print("\nMEMBRES")
        await donner_role(guild, guild.owner_id, roles.get(ROLE_NACTIMEL))  # toi, le proprio
        await donner_role(guild, guild.me.id, roles.get(ROLE_BOTS))      # ce bot
        await appliquer_reglages(guild, roles, salons)
        await changer_de_saison_si_besoin(guild, roles, salons)  # avant MESSAGES : le classement est à jour
        postes = await appliquer_messages(guild, salons)
        await synchroniser_legende(guild, roles, charger_classement())
        await appliquer_automod(guild, roles, salons)
        lister_hors_config(guild, geres, roles)
        print("\n🥛 Configuration terminée !")
        rappeler_regles_a_accepter(guild)
        if not RESTER_EN_LIGNE:
            await client.close()
            return
        await passer_en_ligne(guild, roles, salons, postes)
        print(f"\n🛡️  NBot en ligne : /battle, /aura, /lfg, /anniversaire, /temps-de-jeu"
              f"{', défi du jour à ' + str(DEFI_JOUR_HEURE) + 'h' if DEFI_DU_JOUR else ''}, 👍/👎 sous les "
              f"propositions{', historique dans #logs' if HISTORIQUE_NBOT else ''}. "
              + ("Hébergé : il reste en ligne 24h/24." if HEBERGE else
                 "Laisse cette fenêtre ouverte pendant que vous jouez (Ctrl+C pour l'arrêter)."))
    except Exception:
        print("\n❌ Erreur inattendue :")
        traceback.print_exc()
        await client.close()


def lire_token():
    """Le token du bot : variable DISCORD_TOKEN, sinon fichier token.txt posé à côté du script
    (pratique sur un hébergeur), sinon demandé au clavier. Jamais écrit dans ce fichier-ci."""
    if os.getenv("DISCORD_TOKEN"):
        return os.getenv("DISCORD_TOKEN").strip()
    fichier = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.txt")
    if os.path.exists(fichier):
        with open(fichier, encoding="utf-8-sig") as f:
            return f.read().strip()
    if sys.stdin and sys.stdin.isatty():
        return input("Colle le token du bot puis Entrée : ").strip()
    sys.exit("❌ Pas de token : mets-le dans la variable DISCORD_TOKEN (avec Docker : dans le fichier .env), "
             "ou dans un fichier token.txt à côté du script, avec juste le token dedans.")


async def demarrer(token):
    """Comme client.run(), avec une roue de secours : si PRESENCE INTENT n'est pas activé dans le
    Developer Portal, Discord refuse la connexion ; NBot se reconnecte alors sans. Tout marche,
    sauf le concours de temps de jeu (en pause jusqu'à ce que l'option soit activée)."""
    async with client:
        await client.login(token)
        try:
            await client.connect()
        except discord.PrivilegedIntentsRequired:
            if not intents.presences:
                raise  # c'est SERVER MEMBERS ou MESSAGE CONTENT qui manque : NBot en a besoin
            print("⚠️ PRESENCE INTENT n'est pas activé : NBot démarre sans le concours de temps de jeu.\n"
                  "   Pour l'avoir : Developer Portal → ton appli → Bot → Privileged Gateway Intents → "
                  "PRESENCE INTENT, Save Changes, puis relance NBot.")
            intents.presences = False
            interne = getattr(getattr(client, "_connection", None), "_intents", None)
            if interne is not None:  # discord.py garde en principe le même objet ; au cas où
                interne.presences = False
            await client.connect()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # pour les emojis sous Windows
    token = lire_token()
    try:
        discord.utils.setup_logging(level=logging.WARNING, root=False)
        asyncio.run(demarrer(token))
    except KeyboardInterrupt:
        pass  # Ctrl+C (ou l'arrêt du conteneur) : NBot s'arrête proprement
    except discord.LoginFailure:
        print("❌ Token invalide. Regénère-le : Developer Portal → ton appli → Bot → Reset Token.")
    except discord.PrivilegedIntentsRequired:
        print("❌ Il faut activer 2 options du bot : Developer Portal → ton appli → Bot → Privileged Gateway "
              "Intents → SERVER MEMBERS INTENT et MESSAGE CONTENT INTENT, puis Save Changes.")
    except Exception as erreur:
        print(f"❌ Connexion à Discord impossible : {erreur}")
    if sys.stdin and sys.stdin.isatty():
        input("\nAppuie sur Entrée pour fermer…")
