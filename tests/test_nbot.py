"""Tests hors ligne de NBot : battles, duels, /battle, classement, saisons, rôle de légende,
garde des droits, historique, /aura, défi du jour, anniversaires, /lfg, veille, mot du matin,
temps de jeu (et plus de niveaux)
(faux discord.py, aucun réseau, rien n'est écrit à côté du vrai script).
Usage, depuis le dossier du dépôt : py -I tests/test_nbot.py   (ou python3 -I tests/test_nbot.py)
Pour tester un autre fichier : py -I tests/test_nbot.py chemin/vers/setup_serveur.py"""
import asyncio
import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import tempfile
from types import SimpleNamespace as NS

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, "stub"))
import discord  # noqa: E402  (le faux)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # pour les emojis sous Windows
SCRIPT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "..", "setup_serveur.py")
spec = importlib.util.spec_from_file_location("setup_serveur", SCRIPT)
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
S.FICHIER_AURA = os.path.join(tempfile.mkdtemp(), "aura.json")  # jamais à côté du vrai script
vraie_saison, vrai_maintenant = S.saison_actuelle, S.maintenant
S.saison_actuelle = lambda: "2026-12"
vrai_sleep = asyncio.sleep
compte = 0


def verifie(condition, message):
    global compte
    if not condition:
        raise AssertionError(message)
    compte += 1


def lire():
    with open(S.FICHIER_AURA, encoding="utf-8") as f:
        return json.load(f)


def ecrire(donnees):
    with open(S.FICHIER_AURA, "w", encoding="utf-8") as f:
        json.dump(donnees, f)


# ── 1. Config ──────────────────────────────────────────────────────────────
noms_roles = [r["nom"] for r in S.ROLES]
verifie(noms_roles[:3] == [S.ROLE_NACTIMEL, S.ROLE_ADMINS, S.ROLE_LEGENDE], noms_roles)
legende_cfg = S.ROLES[2]
verifie(legende_cfg["droits"] == discord.Permissions.none() and not legende_cfg["mentionnable"]
        and legende_cfg["a_part"], legende_cfg)
verifie("📋 Logs" not in noms_roles and not hasattr(S, "ROLE_LOGS"), "rôle de Carl-bot retiré")
verifie(S.HISTORIQUE_NBOT is True and S.SAISONS is True, "historique et saisons activés")
verifie(all(S.ROLE_LEGENDE not in roles for *_, roles in S.QUESTION_ARRIVEE["choix"]), "pas dans l'onboarding")
admin = next(c for c in S.CATEGORIES if c["nom"] == "🔒 ADMIN")
logs = next(s for s in admin["salons"] if s["nom"] == S.SALON_LOGS)
verifie(admin["prive"] == [S.ROLE_ADMINS] and not logs["prive"], "#logs : admins seulement")
disc = next(c for c in S.CATEGORIES if c["nom"] == "💬 DISCUSSIONS")
noms_disc = [s["nom"] for s in disc["salons"]]
verifie(noms_disc.index(S.SALON_CLASSEMENT) == noms_disc.index(S.SALON_BATTLE) + 1
        == noms_disc.index(S.SALON_PROPOSITIONS) - 1, noms_disc)
sujet = next(s["sujet"] for s in disc["salons"] if s["nom"] == S.SALON_BATTLE)
verifie("/battle" in sujet and len(sujet) <= 1024, sujet)
for type_ in ("texte", "vocal"):
    vus = {}
    for cat in S.CATEGORIES:
        for cfg in cat["salons"]:
            if cfg["type"] != type_:
                continue
            for n in [cfg["nom"], *cfg["avant"]]:
                k = S.cle(n)
                verifie(vus.get(k, cfg["nom"]) == cfg["nom"], f"« {k} » partagé : {vus.get(k)} / {cfg['nom']}")
                vus[k] = cfg["nom"]
            if type_ == "texte":
                verifie("'" not in cfg["nom"] and " " not in cfg["nom"] and cfg["nom"] == cfg["nom"].lower(), cfg["nom"])
cles_roles = [S.cle(n) for r in S.ROLES for n in [r["nom"], *r.get("avant", [])]]
verifie(len(cles_roles) == len(set(cles_roles)), cles_roles)
# nouveautés : salon des anniversaires, /lfg dans Gaming, pas de rôles de niveau, accueil, thèmes du défi
verifie(noms_disc.index(S.SALON_ANNIVERSAIRES) == noms_disc.index(S.SALON_PROPOSITIONS) + 1, noms_disc)
anniv_cfg = next(s for s in disc["salons"] if s["nom"] == S.SALON_ANNIVERSAIRES)
verifie(not anniv_cfg["lecture_seule"] and not anniv_cfg["prive"] and "/anniversaire" in anniv_cfg["sujet"], anniv_cfg)
gaming_cfg = next(c for c in S.CATEGORIES if c["nom"] == S.CATEGORIE_GAMING)
verifie(gaming_cfg["prive"] == [S.ROLE_GAMING, S.ROLE_BOTS]
        and sum("/lfg" in (s.get("sujet") or "") for s in gaming_cfg["salons"]) == 2, gaming_cfg)
verifie(noms_roles[noms_roles.index(S.ROLE_BOTS) + 1] == S.ROLE_MEMBRE and not any("Niveau" in n for n in noms_roles)
        and not hasattr(S, "ROLES_NIVEAU"), "plus de rôles de niveau")
bienvenue = S.MESSAGES[S.SALON_BIENVENUE]
verifie("/anniversaire" in bienvenue and f"#{S.SALON_BATTLE}" in bienvenue and "/aura" in bienvenue, bienvenue)
verifie(len(S.THEMES_DEFI_JOUR) >= 11 and len(set(S.THEMES_DEFI_JOUR)) == len(S.THEMES_DEFI_JOUR), "thèmes")
verifie(str(S.FUSEAU) == "Europe/Paris" and vrai_maintenant().tzinfo is S.FUSEAU
        and vraie_saison() == vrai_maintenant().strftime("%Y-%m"), "heure de Paris")
mentionnables = {r["nom"] for r in S.ROLES if r["mentionnable"]}
verifie(mentionnables == {S.ROLE_ADMINS}, mentionnables)  # les membres ne pinguent plus @Gaming & co
verifie(S.SALON_TEMPS_DE_JEU == S.SALON_AUTRES_SUJETS in noms_disc and S.intents.presences is True
        and "/temps-de-jeu" in bienvenue, "concours de temps de jeu dans #autres-sujets")
print("1. config : OK")

# ── 2. Aura d'un message ───────────────────────────────────────────────────
GID = 1000


class Envoye:  # un message posté par NBot
    numero = 9000

    def __init__(self, contenu, kw, salon):
        Envoye.numero += 1
        self.id, self.content, self.kw, self.channel = Envoye.numero, contenu, kw, salon
        self.reactions_ajoutees, self.supprime = [], False
        self.jump_url = f"https://discord.com/channels/{GID}/{salon.id}/{self.id}"

    async def add_reaction(self, emoji):
        self.reactions_ajoutees.append(emoji)

    async def edit(self, content):
        if self.supprime:
            raise discord.HTTPException("message supprimé")
        self.content = content


class Salon:
    def __init__(self, id_):
        self.id, self.mention, self.envois, self.messages = id_, f"<#{id_}>", [], []
        self.historique, self.panne = [], False

    async def send(self, contenu, **kw):
        if self.panne:
            raise discord.HTTPException("Discord ne répond pas")
        self.envois.append(contenu)
        self.messages.append(Envoye(contenu, kw, self))
        return self.messages[-1]

    def history(self, limit=None, after=None):
        async def lire_historique():
            suivants = [m for m in self.historique if after is None or m.id > after.id]
            for message in suivants[:limit]:
                yield message
        return lire_historique()


ARENE, PROPOS, GENERAL, CLASSEMENT, LOGS = Salon(500), Salon(501), Salon(502), Salon(503), Salon(504)
ANNIV, JEUX = Salon(505), Salon(510)
ALICE, BOB, CAROL, DAVE, ERIN, FRANK, GINA = (NS(id=i, bot=False, mention=f"<@{i}>") for i in range(11, 18))
UN_BOT = NS(id=5, bot=True, mention="<@5>")


class Msg:
    numero = 2000

    def __init__(self, contenu="", auteur=ALICE, salon=ARENE, fichiers=(), autocollants=(), mentions=()):
        Msg.numero += 1
        self.id, self.content, self.author, self.channel = Msg.numero, contenu, auteur, salon
        self.guild, self.attachments, self.stickers = NS(id=GID), list(fichiers), list(autocollants)
        self.mentions, self.reactions_ajoutees, self.reponses = list(mentions), [], []
        self.reference, self.reactions = None, []
        self.jump_url = f"https://discord.com/channels/{GID}/{salon.id}/{self.id}"

    async def add_reaction(self, emoji):
        self.reactions_ajoutees.append(emoji)

    async def reply(self, contenu, **kw):
        self.reponses.append(contenu)


PHOTO = NS(content_type="image/png", filename="a.png")
GIF = NS(content_type="image/gif", filename="a.gif")
TENOR = "https://tenor.com/view/aura-sigma-gif-123"
for contenu, fichiers, autocollants, attendu in [
    ("", (), (), 0), ("salut", (), (), 0), ("+1000 aura 🗿", (), (), 2), ("🗿" * 12, (), (), 20),
    ("<a:feu:456> 🔥", (), (), 4), (TENOR, (), (), 15), ("https://i.imgur.com/x.png", (), (), 0),
    ("", (PHOTO,), (), 15), ("", (GIF,), (), 15), ("", (NS(content_type="video/mp4", filename="v.mp4"),), (), 0),
    ("", (), (NS(),), 10), ("🔥 " + TENOR, (PHOTO,), (NS(),), 42),
    # le menu GIF de Discord passe par Klipy depuis 2026 ; seul le vrai nom du site compte
    ("https://klipy.com/gifs/aura-sigma-xyz", (), (), 15), ("https://static.klipy.com/ii/abc/aura.gif", (), (), 15),
    ("https://media.giphy.com/media/abc/giphy.gif", (), (), 15), ("https://KLIPY.com/gifs/x", (), (), 15),
    ("https://piege.example/aura.gif?site=tenor.com", (), (), 0), ("https://tenor.com.piege.example/x", (), (), 0),
    ("https://notklipy.com/gifs/x", (), (), 0), ("https://[::1/x tenor.com", (), (), 0),
]:
    obtenu = S.aura_du_message(Msg(contenu, fichiers=fichiers, autocollants=autocollants))
    verifie(obtenu == attendu, f"{contenu!r} → {obtenu}, attendu {attendu}")
print("2. aura d'un message : OK")


# ── Un faux serveur : membres, rôle de légende, journal d'audit ──────────
class Role:
    def __init__(self, id_, nom, guild, droits=None):
        self.id, self.name, self.guild = id_, nom, guild
        self.permissions = droits if droits is not None else discord.Permissions.none()
        self.modifs = []

    @property
    def members(self):
        return [m for m in self.guild.membres.values() if self in m.roles]

    def is_default(self):
        return self.id == self.guild.id

    def __eq__(self, autre):
        return getattr(autre, "id", None) == self.id

    def __hash__(self):
        return self.id

    async def edit(self, permissions, reason=None):
        self.modifs.append(permissions)
        self.permissions = permissions


class Membre:
    def __init__(self, gens, roles=()):
        self.id, self.mention, self.bot = gens.id, gens.mention, gens.bot
        self.display_name = self.name = f"membre{gens.id}"
        self.nick, self.roles, self.voice, self.guild, self.appels = None, list(roles), None, None, 0
        self.display_avatar = NS(url=f"https://cdn.discordapp.com/avatars/{gens.id}.png")

    async def add_roles(self, *roles, reason=None):
        self.appels += 1
        self.roles.extend(roles)

    async def remove_roles(self, *roles, reason=None):
        self.appels += 1
        for role in roles:
            self.roles.remove(role)


class Serveur:
    def __init__(self):
        self.id, self.membres, self.audit = GID, {}, []
        self.voice_channels, self.afk_channel = [], None

    @property
    def members(self):
        return list(self.membres.values())

    def get_member(self, id_):
        return self.membres.get(id_)

    def audit_logs(self, limit=5, action=None):
        async def entrees():
            for entree in self.audit:
                yield entree
        return entrees()


SERVEUR = Serveur()
LEGENDE = Role(7777, S.ROLE_LEGENDE, SERVEUR)
GAMING = Role(7001, S.ROLE_GAMING, SERVEUR)
for gens in (ALICE, BOB, CAROL, DAVE, ERIN, FRANK, GINA):
    SERVEUR.membres[gens.id] = Membre(gens)
    SERVEUR.membres[gens.id].guild = SERVEUR
M = SERVEUR.membres
S.etat.pret, S.etat.guild = True, SERVEUR
S.etat.roles = {S.ROLE_LEGENDE: LEGENDE, S.ROLE_GAMING: GAMING}


def config_du_salon(nom):
    """(catégorie, salon) tels qu'ils sont dans la config du script."""
    for categorie in S.CATEGORIES:
        for cfg in categorie["salons"]:
            if cfg["nom"] == nom:
                return categorie, cfg
    raise KeyError(nom)


S.etat.salons = {nom: (salon, *config_du_salon(nom)) for nom, salon in [
    (S.SALON_BATTLE, ARENE), (S.SALON_PROPOSITIONS, PROPOS), (S.SALON_GENERAL, GENERAL),
    (S.SALON_CLASSEMENT, CLASSEMENT), (S.SALON_LOGS, LOGS), (S.SALON_ANNIVERSAIRES, ANNIV),
    ("🕹️・autres-jeux", JEUX)]}

TABLEAU = Envoye(S.texte_classement(S.charger_classement()), {}, CLASSEMENT)  # posté au lancement
S.etat.msg_classement = TABLEAU


def avec_legende():
    return sorted(m.id for m in LEGENDE.members)


def reaction(msg, user_id, bot=False, ajout=True, emoji="🔥"):
    return NS(guild_id=GID, channel_id=msg.channel.id, message_id=msg.id, user_id=user_id, emoji=emoji,
              member=NS(bot=bot) if ajout else None)


class Horloge:
    """Remplace asyncio.sleep pour NBot : le test décide quand le temps passe."""
    def __init__(self):
        self.file = asyncio.Queue()

    async def sleep(self, secondes):
        fin = asyncio.Event()
        await self.file.put((secondes, fin))
        await fin.wait()


async def sleep_rapide(secondes):
    await vrai_sleep(0)


# ── 3. Battle ouverte (« !battle ») → classement de la saison + légende ──
async def battle_ouverte():
    horloge = Horloge()
    S.asyncio.sleep = horloge.sleep
    hasard = iter([0.5, 0.05, 0.5, 0.5, 0.5])  # le 2e post fait un coup critique
    S.random.random = lambda: next(hasard)
    try:
        tache = asyncio.create_task(S.on_message(Msg("!battle", ALICE)))
        attente, fin = await horloge.file.get()
        verifie(attente == 50 and "BATTLE D'AURA" in ARENE.envois[-1] and "**60 secondes**" in ARENE.envois[-1],
                (attente, ARENE.envois))
        m1, m2 = Msg(TENOR, ALICE), Msg("", ALICE, fichiers=(PHOTO,))
        m3, m4 = Msg("<:aura:123> 🔥 🗿", BOB), Msg("", BOB, autocollants=(NS(),))
        for m in (m1, m2, m3, m4, Msg("salut", CAROL)):
            await S.on_message(m)
        deja = Msg("!battle 30", BOB)
        await S.on_message(deja)
        verifie("déjà en cours" in deja.reponses[0] and m2.reactions_ajoutees == ["💥"], deja.reponses)
        fin.set()
        attente, fin = await horloge.file.get()
        await S.on_message(Msg("🗿" * 12, ALICE))
        for payload in (reaction(m2, BOB.id), reaction(m2, CAROL.id), reaction(m1, ALICE.id)):
            await S.on_raw_reaction_add(payload)
        fin.set()
        await tache
    finally:
        S.asyncio.sleep = vrai_sleep
        S.random.random = lambda: 0.5


asyncio.run(battle_ouverte())
# Alice : 15 + 45 + 20 + 2 réactions × 5 = 90 ; Bob : 6 + 10 = 16
verifie(ARENE.envois[-1] == "🛑 **STOP !**\n\n🏆 <@11> gagne la battle d'aura avec **90 aura** ! +∞ aura 🗿\n\n"
                            "🥇 <@11> — 90 aura\n🥈 <@12> — 16 aura\n\n📊 Classement mis à jour dans <#503>",
        ARENE.envois[-1])
verifie(lire() == {"saison": "2026-12", "scores": {"11": {"aura": 90, "victoires": 1}, "12": {"aura": 16, "victoires": 0}},
                   "palmares": []}, lire())
verifie(TABLEAU.content == "🏆 **Classement d'aura — saison de décembre 2026** (top 5)\n\n"
                          "🥇 <@11> — **90** aura · 1 victoire\n🥈 <@12> — **16** aura\n\n"
                          f"Le n°1 reçoit le rôle **{S.ROLE_LEGENDE}**. Gagne de l'aura dans <#500> (battles, "
                          "duels et défi du jour) pour monter sur le podium !", TABLEAU.content)
verifie(avec_legende() == [11], avec_legende())
print("3. battle ouverte, classement, légende : OK")


# ── 4. Duel via « !battle @Bob 30 » : le n°1 change ───────────────────────
async def duel():
    ARENE.envois.clear()
    ARENE.messages.clear()
    horloge = Horloge()
    S.asyncio.sleep = horloge.sleep
    S.DEFI_ATTENTE = 5
    try:
        tache = asyncio.create_task(S.on_message(Msg("!battle <@12> 30", ALICE, mentions=[BOB])))
        while not ARENE.messages:
            await vrai_sleep(0)
        defi = ARENE.messages[0]
        verifie("<@11> défie <@12> en duel d'aura (30 secondes)" in defi.content
                and defi.kw["allowed_mentions"].users == [BOB], defi.content)
        await S.on_message(Msg("", BOB, fichiers=(GIF,)))  # avant d'accepter : ne compte pas
        await S.on_raw_reaction_add(reaction(defi, CAROL.id, emoji="⚔️"))  # pas défiée : rien
        await S.on_raw_reaction_add(reaction(defi, BOB.id, emoji="⚔"))
        attente, fin = await horloge.file.get()
        verifie(attente == 20 and "<@11> vs <@12>" in ARENE.envois[-1], ARENE.envois[-1])
        b1 = Msg(TENOR, BOB)
        for m in (Msg("", ALICE, fichiers=(PHOTO,)), b1, Msg("", CAROL, fichiers=(GIF,))):
            await S.on_message(m)
        for qui in (CAROL.id, DAVE.id):
            await S.on_raw_reaction_add(reaction(b1, qui))
        fin.set()
        attente, fin = await horloge.file.get()
        fin.set()
        await tache
    finally:
        S.asyncio.sleep = vrai_sleep


asyncio.run(duel())
verifie(ARENE.envois[-1].startswith("🛑 **STOP !**\n\n🏆 <@12> gagne le duel d'aura avec **25 aura**"), ARENE.envois[-1])
verifie(lire()["scores"] == {"11": {"aura": 105, "victoires": 1}, "12": {"aura": 41, "victoires": 1}}, lire())
verifie(avec_legende() == [11], "Alice reste n°1 (105 contre 41)")
print("4. duel : OK")

# ── 5. Saisons ─────────────────────────────────────────────────────────────
verifie(S.nom_saison("2026-12") == "décembre 2026" and S.nom_saison("2027-01") == "janvier 2027"
        and S.nom_saison("toujours") == "toujours", "noms de saisons")
ecrire({"saison": "2026-11", "palmares": [], "scores": {
    "11": {"aura": 90, "victoires": 2}, "12": {"aura": 90, "victoires": 1}, "13": {"aura": 40, "victoires": 0},
    "14": {"aura": 10, "victoires": 0}}})
SERVEUR.membres[CAROL.id].roles.append(LEGENDE)  # Carol a le rôle par erreur
ARENE.envois.clear()
ARENE.messages.clear()
asyncio.run(S.changer_de_saison_si_besoin(SERVEUR, S.etat.roles, S.etat.salons))
verifie(lire() == {"saison": "2026-12", "scores": {}, "palmares": [
    {"saison": "2026-11", "podium": [["11", 90], ["12", 90], ["13", 40]]}]}, lire())
annonce = ARENE.messages[-1]
verifie(annonce.content == "🏁 **Fin de la saison d'aura de novembre 2026 !**\n\n🥇 <@11> — **90** aura\n"
                           "🥇 <@12> — **90** aura\n🥉 <@13> — **40** aura\n\n🗿 <@11> et <@12> deviennent les légendes "
                           "de novembre 2026 ! Le classement repart à zéro : bienvenue dans la saison de décembre "
                           "2026 ✨", annonce.content)
verifie(annonce.kw["allowed_mentions"].users is True and annonce.kw["allowed_mentions"].everyone is False, "pings")
verifie(TABLEAU.content == "🏆 **Classement d'aura — saison de décembre 2026** (top 5)\n\nPersonne n'a encore "
                          "d'aura cette saison…\n\n🗿 Légende de novembre 2026 : <@11> et <@12>\nLe n°1 reçoit le rôle "
                          f"**{S.ROLE_LEGENDE}**. Gagne de l'aura dans <#500> (battles, duels et défi du jour) pour monter "
                          "sur le podium !", TABLEAU.content)
verifie(avec_legende() == [11, 12], "les légendes gardent le rôle, Carol le perd")
nb = len(ARENE.envois)
asyncio.run(S.changer_de_saison_si_besoin(SERVEUR, S.etat.roles, S.etat.salons))
verifie(len(ARENE.envois) == nb and lire()["palmares"][-1]["saison"] == "2026-11", "même mois : rien")
# 1re battle de décembre : Carol devient n°1 → le rôle passe à elle seule
réponse = asyncio.run(S.mettre_a_jour_classement({CAROL.id: 30, DAVE.id: 10}))
verifie(avec_legende() == [13] and "<#503>" in réponse, avec_legende())
# saison vide : pas d'annonce, pas de palmarès
S.saison_actuelle = lambda: "2027-01"
ecrire({"saison": "2026-12", "scores": {}, "palmares": []})
asyncio.run(S.changer_de_saison_si_besoin(SERVEUR, S.etat.roles, S.etat.salons))
verifie(lire() == {"saison": "2027-01", "scores": {}, "palmares": []} and len(ARENE.envois) == nb, lire())
verifie(avec_legende() == [], "personne n'a jamais gagné : personne n'a le rôle")
# fin de mois pendant une battle : la saison change avant que les points soient ajoutés
ecrire({"saison": "2026-12", "palmares": [], "scores": {"11": {"aura": 50, "victoires": 1}}})
asyncio.run(S.mettre_a_jour_classement({BOB.id: 20, CAROL.id: 5}))
verifie(lire()["saison"] == "2027-01" and set(lire()["scores"]) == {"12", "13"}
        and lire()["palmares"][-1] == {"saison": "2026-12", "podium": [["11", 50]]}, lire())
verifie(avec_legende() == [12], avec_legende())
# saisons désactivées : jamais de remise à zéro
S.SAISONS = False
asyncio.run(S.changer_de_saison_si_besoin(SERVEUR, S.etat.roles, S.etat.salons))
verifie(lire()["saison"] == "2027-01" and S.texte_classement(lire()).startswith("🏆 **Classement d'aura** (top 5)"),
        "SAISONS = False")
S.SAISONS = True
# ancien format (avant les saisons) : repris dans la saison en cours
ecrire({"11": {"aura": 7, "victoires": 0}})
verifie(S.charger_classement() == {"saison": "2027-01", "scores": {"11": {"aura": 7, "victoires": 0}}, "palmares": []},
        S.charger_classement())
with open(S.FICHIER_AURA, "w", encoding="utf-8") as f:
    f.write("{ pas du json")
verifie(S.charger_classement()["scores"] == {} and os.path.exists(S.FICHIER_AURA + ".illisible"), "fichier abîmé")
S.saison_actuelle = lambda: "2026-12"
print("5. saisons : OK")

# ── 6. Légende : règles et garde ──────────────────────────────────────────
verifie(S.legendes({"scores": {"1": {"aura": 5}, "2": {"aura": 5}, "3": {"aura": 1}}, "palmares": []}) == {1, 2}, "ex aequo")
verifie(S.legendes({"scores": {}, "palmares": [{"saison": "x", "podium": [["4", 9], ["5", 3]]}]}) == {4}, "champion")
verifie(S.legendes({"scores": {}, "palmares": []}) == set(), "personne")
ecrire({"saison": "2026-12", "scores": {"11": {"aura": 50, "victoires": 1}}, "palmares": []})
asyncio.run(S.synchroniser_legende(SERVEUR, S.etat.roles, S.charger_classement()))
verifie(avec_legende() == [11], avec_legende())
S.asyncio.sleep = sleep_rapide  # auteur_action attend 1,5 s le journal d'audit
SERVEUR.audit = [NS(user=NS(id=12, mention="<@12>"), target=NS(id=DAVE.id), reason=None,
                    created_at=discord.utils.utcnow())]
dave = SERVEUR.membres[DAVE.id]
avant = NS(roles=list(dave.roles), nick=None, name="dave", guild=SERVEUR)
dave.roles.append(LEGENDE)  # un admin donne le rôle à Dave à la main
apres = NS(roles=list(dave.roles), nick=None, name="dave", guild=SERVEUR, mention=dave.mention, id=dave.id)
asyncio.run(S.on_member_update(avant, apres))
verifie(avec_legende() == [11], "NBot reprend le rôle donné à la main")
verifie(LOGS.envois and f"+{S.ROLE_LEGENDE} par <@12>" in LOGS.envois[-1], LOGS.envois)  # et l'historique le note
print("6. légende : OK")

# ── 7. Garde des droits des rôles ─────────────────────────────────────────
GAMING.permissions = discord.Permissions(kick_members=True)  # un admin donne « expulser » à Gaming
SERVEUR.audit = [NS(user=NS(id=999, mention="<@999>"), target=NS(id=GAMING.id), reason=None,  # la correction de NBot
                    created_at=discord.utils.utcnow()),
                 NS(user=NS(id=12, mention="<@12>"), target=NS(id=GAMING.id), reason=None,
                    created_at=discord.utils.utcnow())]
asyncio.run(S.on_guild_role_update(None, GAMING))
verifie(GAMING.permissions == discord.Permissions.none() and GAMING.modifs == [discord.Permissions.none()], GAMING.modifs)
verifie(LOGS.envois[-1] == f"🚨 Droits du rôle « {S.ROLE_GAMING} » modifiés par <@12> : remis comme dans la config",
        LOGS.envois[-1])
LEGENDE.permissions = discord.Permissions(administrator=True)
asyncio.run(S.on_guild_role_update(None, LEGENDE))
verifie(LEGENDE.permissions == discord.Permissions.none(), "légende : jamais de droits")
TOUT_LE_MONDE = Role(GID, "@everyone", SERVEUR, droits=discord.Permissions(view_channel=True, mention_everyone=True))
asyncio.run(S.on_guild_role_update(None, TOUT_LE_MONDE))
verifie(TOUT_LE_MONDE.permissions == S.DROITS_TOUT_LE_MONDE, "@everyone remis")
inconnu = Role(4242, "Rôle à la main", SERVEUR, droits=discord.Permissions(kick_members=True))
nb = len(LOGS.envois)
asyncio.run(S.on_guild_role_update(None, inconnu))
asyncio.run(S.on_guild_role_update(None, GAMING))  # déjà comme la config : rien
verifie(inconnu.modifs == [] and GAMING.modifs == [discord.Permissions.none()] and len(LOGS.envois) == nb, "rien à faire")
S.asyncio.sleep = vrai_sleep
print("7. garde des droits : OK")


# ── 8. /battle ─────────────────────────────────────────────────────────────
class Reponse:
    def __init__(self):
        self.messages, self.kw, self.modifs = [], [], []

    async def send_message(self, contenu=None, ephemeral=False, **kw):
        self.messages.append((contenu, ephemeral))
        self.kw.append(kw)

    async def edit_message(self, **kw):
        self.modifs.append(kw)


def interaction(user, salon=ARENE):
    return NS(user=user, channel_id=salon.id, response=Reponse())


verifie(S.arbre.commandes["battle"] is S.commande_battle, "commande enregistrée")
verifie(set(S.arbre.commandes) == {"battle", "aura", "lfg", "anniversaire", "temps-de-jeu"}
        and S.arbre.commandes["anniversaire"] is S.groupe_anniversaire
        and set(S.groupe_anniversaire.commandes) == {"ajouter", "retirer"}, S.arbre.commandes)
for fonction in (S.commande_aura, S.commande_lfg, S.anniversaire_ajouter, S.commande_temps_de_jeu):
    for options in fonction.options_discord:
        for texte_option in options.values():
            if isinstance(texte_option, str):
                verifie(0 < len(texte_option) <= 100, texte_option)
choix = next(d["duree"] for d in S.commande_battle.options_discord if isinstance(d.get("duree"), list))
textes = next(d for d in S.commande_battle.options_discord if "adversaire" in d)
verifie([c.value for c in choix] == [15, 30, 60, 120, 300] and all(len(t) <= 100 for t in textes.values())
        and set(textes) == {"adversaire", "adversaire2", "adversaire3", "duree"}, (choix, textes))
verifie(any(d.get("duree") == "durée" for d in S.commande_battle.options_discord), "option affichée « durée »")


async def commandes_slash():
    lancees = []

    async def faux_battle(salon, auteur, duree):
        lancees.append(("battle", salon.id, auteur.id, duree))

    async def faux_defi(salon, auteur, defies, duree):
        lancees.append(("defi", salon.id, auteur.id, [d.id for d in defies], duree))

    vrais = S.lancer_battle, S.lancer_defi
    S.lancer_battle, S.lancer_defi = faux_battle, faux_defi
    try:
        i = interaction(ALICE)
        await S.commande_battle(i)
        verifie(lancees[-1] == ("battle", 500, 11, 60) and i.response.messages == [("⚡ C'est parti !", True)], i.response.messages)
        i = interaction(ALICE)
        await S.commande_battle(i, adversaire=BOB, adversaire2=CAROL, adversaire3=BOB, duree=S.DUREES[1])
        verifie(lancees[-1] == ("defi", 500, 11, [12, 13], 30) and i.response.messages[0][1], lancees[-1])
        for adversaire in (ALICE, UN_BOT):
            i = interaction(ALICE)
            await S.commande_battle(i, adversaire=adversaire)
            verifie("quelqu'un d'autre" in i.response.messages[0][0] and i.response.messages[0][1], i.response.messages)
        i = interaction(ALICE, GENERAL)
        await S.commande_battle(i)
        verifie(i.response.messages == [("Les battles, c'est dans <#500> !", True)], i.response.messages)
        S.battles[ARENE.id] = S.Battle()
        i = interaction(BOB)
        await S.commande_battle(i)
        verifie("déjà en cours" in i.response.messages[0][0], i.response.messages)
        S.battles.clear()
        S.etat.pret = False
        i = interaction(BOB)
        await S.commande_battle(i)
        verifie("démarre" in i.response.messages[0][0], i.response.messages)
        S.etat.pret = True
        verifie(len(lancees) == 2, lancees)
        # « !battle » tapé : mêmes fonctions, mêmes arguments
        await S.on_message(Msg("!battle 60 <@12>", ALICE, mentions=[BOB]))
        await S.on_message(Msg("!battle 999", BOB))
        verifie(lancees[-2:] == [("defi", 500, 11, [12], 60), ("battle", 500, 12, 300)], lancees)
    finally:
        S.lancer_battle, S.lancer_defi = vrais


asyncio.run(commandes_slash())
sortie = []
S.print = lambda *a, **k: sortie.append(" ".join(map(str, a)))
asyncio.run(S.synchroniser_commandes(SERVEUR))
verifie(S.arbre.copies == [SERVEUR] and S.arbre.synchros == [SERVEUR] and "prête" in sortie[-1], sortie)
S.arbre.erreur = discord.HTTPException("Missing Access")
asyncio.run(S.synchroniser_commandes(SERVEUR))
verifie("applications.commands" in sortie[-1], sortie[-1])
del S.print
print("8. /battle : OK")

# ── 9. Historique et mode hébergé ─────────────────────────────────────────
verifie(S.actif(GID) and S.en_ligne(GID), "historique actif par défaut")
voulus = S.messages_voulus()
verifie(voulus[S.SALON_CLASSEMENT][0] == S.texte_classement(S.charger_classement()), "classement au lancement")
print("9. historique : OK")

# ── 10. Défis sans réponse ou à plusieurs, égalités, « !battle » tapé ──────
async def sans_reponse():
    ARENE.envois.clear()
    S.DEFI_ATTENTE = 0.05
    await S.on_message(Msg("!battle 60 <@13>", ALICE, mentions=[CAROL]))
    verifie(ARENE.envois[-1] == "⌛ <@13> n'a pas accepté à temps : défi annulé." and S.battles == {}, ARENE.envois)


async def a_plusieurs():  # Bob accepte, Carol non : Alice et Bob jouent, seule Alice marque
    ARENE.envois.clear()
    ARENE.messages.clear()
    horloge = Horloge()
    S.asyncio.sleep = horloge.sleep
    S.DEFI_ATTENTE = 0.1
    try:
        tache = asyncio.create_task(S.on_message(Msg("!battle <@12> <@13> 15", ALICE, mentions=[BOB, CAROL])))
        while not ARENE.messages:
            await vrai_sleep(0)
        verifie("défie <@12> et <@13>" in ARENE.messages[0].content and "Cliquez" in ARENE.messages[0].content,
                ARENE.messages[0].content)
        await S.on_raw_reaction_add(reaction(ARENE.messages[0], BOB.id, emoji="⚔️"))
        attente, fin = await horloge.file.get()
        verifie(attente == 15 and "<@11> vs <@12> !" in ARENE.envois[-1], ARENE.envois[-1])
        await S.on_message(Msg("", ALICE, fichiers=(PHOTO,)))
        await S.on_message(Msg("", CAROL, fichiers=(PHOTO,)))  # n'a pas accepté : ne marque pas
        fin.set()
        await tache
    finally:
        S.asyncio.sleep = vrai_sleep


ecrire({"saison": "2026-12", "scores": {"11": {"aura": 50, "victoires": 1}}, "palmares": []})
asyncio.run(sans_reponse())
asyncio.run(a_plusieurs())
verifie(ARENE.envois[-1].endswith("🥇 <@11> — 15 aura\n🥈 <@12> — 0 aura\n\n"
                                  "🙈 Un seul joueur a marqué : cette battle ne compte pas pour le classement."),
        ARENE.envois[-1])
verifie(lire()["scores"] == {"11": {"aura": 50, "victoires": 1}}, "un seul marqueur : classement inchangé")
b = S.Battle()
b.aura, b.noms, b.auteurs = {1: 20, 2: 20, 3: 5}, {1: "<@1>", 2: "<@2>", 3: "<@3>"}, {7: 1, 8: 2, 9: 3}
verifie(S.resultats(b) == "🤝 Égalité parfaite entre <@1> et <@2> avec **20 aura** !\n\n"
                          "🥇 <@1> — 20 aura\n🥇 <@2> — 20 aura\n🥉 <@3> — 5 aura", S.resultats(b))
verifie(S.resultats(S.Battle()).startswith("💀") and S.resultats(S.Battle(joueurs=[1, 2])).startswith("💀"), "vide")


async def tapees():
    lancees = []

    async def faux_battle(salon, auteur, duree):
        lancees.append(duree)

    async def faux_defi(salon, auteur, defies, duree):
        lancees.append(([d.id for d in defies], duree))

    vrais = S.lancer_battle, S.lancer_defi
    S.lancer_battle, S.lancer_defi = faux_battle, faux_defi
    try:
        for contenu, mentions, attendu in [("!battle", [], 60), ("!battle 5", [], 15), ("!BATTLE 45", [], 45),
                                           ("!battle abc", [], 60), ("!battle <@12> <@5> <@13> 20", [BOB, UN_BOT, CAROL],
                                                                     ([12, 13], 20))]:
            await S.on_message(Msg(contenu, ALICE, mentions=mentions))
            verifie(lancees[-1] == attendu, (contenu, lancees))
        for contenu, mentions in [("!battle <@11> 30", [ALICE]), ("!battle <@5>", [UN_BOT])]:
            m = Msg(contenu, ALICE, mentions=mentions)
            await S.on_message(m)
            verifie("Tague quelqu'un d'autre" in m.reponses[0], m.reponses)
        total = len(lancees)
        await S.on_message(Msg("!battle", BOB, salon=GENERAL))
        await S.on_message(Msg("!battle", UN_BOT))
        p = Msg("Idée : un salon musique", BOB, salon=PROPOS)
        await S.on_message(p)
        verifie(p.reactions_ajoutees == ["👍", "👎"], p.reactions_ajoutees)
        S.etat.pret = False
        await S.on_message(Msg("!battle", BOB))
        S.etat.pret = True
        verifie(len(lancees) == total, "rien d'autre lancé")
    finally:
        S.lancer_battle, S.lancer_defi = vrais


asyncio.run(tapees())
print("10. défis, égalités, !battle tapé : OK")

# ── 11. Niveaux retirés (Nactimel n'en veut pas) ────────────────────────────
verifie(not any(hasattr(S, nom) for nom in ("xp_du_message", "xp_du_vocal", "ajouter_xp", "synchroniser_niveaux",
                                             "niveau_de", "barre")), "plus de code de niveaux")
ecrire({"saison": "2026-12", "scores": {}, "palmares": [], "xp": {"11": 1140}})  # reste de l'ancienne version
for salon in (GENERAL, PROPOS, ARENE):
    salon.envois.clear()
    salon.messages.clear()
asyncio.run(S.on_message(Msg("salut", ALICE, salon=GENERAL)))
p = Msg("Idée : un salon dessin", BOB, salon=PROPOS)
asyncio.run(S.on_message(p))
verifie(lire()["xp"] == {"11": 1140} and GENERAL.envois == [] and PROPOS.envois == []
        and p.reactions_ajoutees == ["👍", "👎"], (lire(), GENERAL.envois))
print("11. niveaux retirés : OK")

# ── 12. Carte /aura ─────────────────────────────────────────────────────────
ecrire({"saison": "2026-12",
        "scores": {"11": {"aura": 1234, "victoires": 2, "defis": 1}, "12": {"aura": 1234, "victoires": 0},
                   "13": {"aura": 40, "victoires": 0}},
        "palmares": [{"saison": "2026-10", "podium": [["12", 50], ["11", 30]]},
                     {"saison": "2026-11", "podium": [["11", 90], ["13", 90], ["14", 10]]}],
        "xp": {"11": 1160, "12": 4680}})
for membre in M.values():
    membre.roles = []
M[ALICE.id].roles = [LEGENDE]
FINE = " "


def carte(qui, salon=ARENE, membre=None):
    i = interaction(M[qui.id], salon)
    asyncio.run(S.commande_aura(i, membre))
    return i


i = carte(ALICE)
embed = i.response.kw[0]["embed"]
verifie(i.response.messages == [(None, False)] and embed.title == "✨ Carte d'aura de membre11"
        and embed.thumbnail == "https://cdn.discordapp.com/avatars/11.png" and embed.colour == 0x1ABC9C, embed.title)
verifie(embed.description == f"**{S.ROLE_LEGENDE}**\n"
                             f"🏆 Saison de décembre 2026 : 🥇 1er · **1{FINE}234** aura · 2 victoires · 1 défi du jour\n"
                             "🏅 Palmarès : 🥇 novembre 2026 · 🥈 octobre 2026", embed.description)
i = carte(ALICE, GENERAL, M[BOB.id])
verifie(i.response.messages == [(None, True)], "hors de la battle : visible par toi seul")
verifie(i.response.kw[0]["embed"].description == f"🏆 Saison de décembre 2026 : 🥇 1er · **1{FINE}234** aura\n"
                                                 "🏅 Palmarès : 🥇 octobre 2026", i.response.kw[0]["embed"].description)
i = carte(BOB, membre=M[CAROL.id])
verifie(i.response.kw[0]["embed"].description == "🏆 Saison de décembre 2026 : 🥉 3e · **40** aura\n"
                                                 "🏅 Palmarès : 🥇 novembre 2026", i.response.kw[0]["embed"].description)
i = carte(ERIN)
verifie(i.response.kw[0]["embed"].description == "🏆 Saison de décembre 2026 : pas encore d'aura",
        i.response.kw[0]["embed"].description)
verifie(S.rang_texte(4) == "4e" and S.nombre(1234567) == f"1{FINE}234{FINE}567", "rang, nombres")
i = interaction(M[ALICE.id], ARENE)
asyncio.run(S.commande_aura(i, UN_BOT))
verifie(i.response.messages == [("🤖 Les bots n'ont pas d'aura (enfin… presque).", True)], i.response.messages)
S.SAISONS = False
i = carte(CAROL)
verifie(i.response.kw[0]["embed"].description.startswith("🏆 Classement : 🥉 3e"), i.response.kw[0]["embed"].description)
S.SAISONS = True
S.etat.pret = False
i = carte(CAROL)
verifie("démarre" in i.response.messages[0][0] and i.response.messages[0][1], i.response.messages)
S.etat.pret = True
print("12. carte /aura : OK")

# ── 13. Défi du jour ────────────────────────────────────────────────────────
moment = [dt.datetime(2026, 12, 4, 17, 59)]
S.maintenant = lambda: moment[0]
vrai_choice = S.random.choice
S.random.choice = lambda options: options[0]
T = S.THEMES_DEFI_JOUR
ecrire({"saison": "2026-12", "scores": {"11": {"aura": 100, "victoires": 1}}, "palmares": []})
S.etat.defi_lance = None
ARENE.envois.clear()
ARENE.messages.clear()


def defi_a(annee, mois, jour, heure, minute=0):
    moment[0] = dt.datetime(annee, mois, jour, heure, minute)
    asyncio.run(S.gerer_defi_du_jour())


defi_a(2026, 12, 4, 17, 59)
verifie(ARENE.envois == [], "avant 18h : rien")
defi_a(2026, 12, 4, 18, 0)
defi = ARENE.messages[-1]
verifie(len(ARENE.envois) == 1 and defi.content == S.texte_defi(T[0])
        and defi.content.startswith(f"🎯 **Défi du jour** : {T[0]}\n\nRéponds à ce message")
        and "Demain à 18h" in defi.content and "**+50 aura**" in defi.content
        and defi.kw["allowed_mentions"].users is False, defi.content)
verifie(lire()["defi_jour"] == {"jour": "2026-12-04", "message": defi.id, "theme": T[0]}
        and lire()["themes_recents"] == [T[0]], lire())
defi_a(2026, 12, 4, 23, 59)
S.etat.defi_lance = None  # comme après un redémarrage : aura.json suffit
defi_a(2026, 12, 4, 23, 59)
verifie(len(ARENE.envois) == 1, "un seul défi par jour, même après un redémarrage")

U = {g.id: NS(id=g.id, bot=False) for g in (ALICE, BOB, CAROL, DAVE, ERIN, FRANK)}
NBOT = NS(id=999, bot=True)


async def en_async(gens):
    for personne in gens:
        yield personne


def reponse(auteur, a_qui, reactions=(), **kw):
    message = Msg(auteur=auteur, salon=ARENE, **kw)
    message.reference = NS(message_id=a_qui) if a_qui else None
    message.reactions = [NS(users=lambda gens=gens: en_async(gens)) for gens in reactions]
    return message


r_bob = reponse(BOB, defi.id, [[U[11], U[13], U[12], NBOT]], fichiers=(GIF,))  # 2 : ni Bob ni NBot
r_carol = reponse(CAROL, defi.id, [[U[11]], [U[11], U[14]]], fichiers=(PHOTO,))  # 2 : Alice (deux fois) et Dave
r_texte = reponse(DAVE, defi.id, [[U[11], U[12], U[13]]], contenu="trop fort")  # sans image : ne participe pas
r_libre = reponse(ALICE, None, [[U[12], U[13], U[14]]], fichiers=(PHOTO,))  # pas une réponse au défi
r_bob2 = reponse(BOB, defi.id, [[U[14]]], autocollants=(NS(),))  # 1 : la meilleure de Bob reste à 2
r_ailleurs = reponse(ERIN, 4242, [[U[11], U[12], U[13]]], fichiers=(PHOTO,))  # répond à un autre message
r_lien = reponse(ERIN, defi.id, [[U[11], U[12], U[13]]], contenu="https://i.imgur.com/x.png")  # lien : non
r_robot = reponse(UN_BOT, defi.id, [[U[11], U[12], U[13]]], fichiers=(PHOTO,))  # un bot ne participe pas
r_avant = reponse(FRANK, defi.id, [[U[11], U[12], U[13]]], fichiers=(PHOTO,))  # plus ancien que le défi
for n, message in enumerate([r_bob, r_carol, r_texte, r_libre, r_bob2, r_ailleurs, r_lien, r_robot], 1):
    message.id = defi.id + n
    message.jump_url = f"https://discord.com/channels/{GID}/500/{message.id}"
r_avant.id = defi.id - 1
ARENE.historique = [r_avant, r_bob, r_carol, r_texte, r_libre, r_bob2, r_ailleurs, r_lien, r_robot]
defi_a(2026, 12, 5, 18, 5)
fin, nouveau = ARENE.messages[-2:]
verifie(fin.content == f"🏁 **Fin du défi du jour** « {T[0]} »\n🏆 <@12> et <@13> gagnent **+50 aura** chacun "
                       f"(2 personnes ont réagi) ! {r_bob.jump_url} {r_carol.jump_url}", fin.content)
mentions = fin.kw["allowed_mentions"]
verifie(mentions.users is True and mentions.everyone is False and mentions.roles is False, "ping des gagnants")
verifie(nouveau.content == S.texte_defi(T[1]), "nouveau défi, avec un autre thème")
d = lire()
verifie(d["scores"] == {"11": {"aura": 100, "victoires": 1}, "12": {"aura": 50, "victoires": 0, "defis": 1},
                        "13": {"aura": 50, "victoires": 0, "defis": 1}}, d["scores"])
verifie(d["defi_jour"] == {"jour": "2026-12-05", "message": nouveau.id, "theme": T[1]}
        and d["themes_recents"] == T[:2], d)
verifie("🥈 <@12> — **50** aura" in TABLEAU.content and "🥈 <@13> — **50** aura" in TABLEAU.content, TABLEAU.content)
verifie(avec_legende() == [11], "Alice reste n°1")
seule = reponse(DAVE, nouveau.id, [], fichiers=(PHOTO,))
seule.id = nouveau.id + 1
ARENE.historique.append(seule)
defi_a(2026, 12, 6, 18, 0)
verifie(ARENE.messages[-2].content == f"🏁 **Fin du défi du jour** « {T[1]} » : aucune réponse n'a eu de "
                                      "réaction, pas de gagnant cette fois.", ARENE.messages[-2].content)
verifie(lire()["scores"] == d["scores"] and ARENE.messages[-1].content == S.texte_defi(T[2]), "pas de bonus")
une = reponse(ERIN, ARENE.messages[-1].id, [[U[11]]], contenu=TENOR)
une.id = ARENE.messages[-1].id + 1
ARENE.historique.append(une)
defi_a(2026, 12, 7, 18, 0)
verifie(ARENE.messages[-2].content == f"🏁 **Fin du défi du jour** « {T[2]} »\n🏆 <@15> gagne **+50 aura** "
                                      f"(1 personne a réagi) ! {une.jump_url}", ARENE.messages[-2].content)
verifie(lire()["scores"]["15"] == {"aura": 50, "victoires": 0, "defis": 1}, lire()["scores"])
# Discord en panne à 18h : le défi d'avant est clos, le nouveau sera posté une minute plus tard
ARENE.panne = True
nb = len(ARENE.envois)
with contextlib.redirect_stdout(io.StringIO()) as sortie_panne:
    defi_a(2026, 12, 8, 18, 0)
verifie(len(ARENE.envois) == nb and "defi_jour" not in lire() and "pas posté" in sortie_panne.getvalue(), lire())
ARENE.panne = False
defi_a(2026, 12, 8, 18, 1)
verifie(len(ARENE.envois) == nb + 1 and ARENE.envois[-1] == S.texte_defi(T[4])
        and lire()["defi_jour"]["jour"] == "2026-12-08", ARENE.envois[-1])
# on garde les 10 derniers thèmes, pas plus
d = lire()
d.pop("defi_jour")
d["themes_recents"] = T[:10]
ecrire(d)
defi_a(2026, 12, 9, 18, 0)
verifie(lire()["themes_recents"] == T[1:11] and ARENE.envois[-1] == S.texte_defi(T[10]), lire()["themes_recents"])
S.DEFI_DU_JOUR = False
nb = len(ARENE.envois)
defi_a(2026, 12, 10, 18, 0)
verifie(len(ARENE.envois) == nb and "défi du jour" not in S.texte_classement(lire()), "défi du jour désactivé")
S.DEFI_DU_JOUR = True
S.random.choice = vrai_choice
print("13. défi du jour : OK")

# ── 14. Anniversaires ───────────────────────────────────────────────────────
S.etat.anniversaires_faits = None
ecrire({"saison": "2026-12", "scores": {}, "palmares": []})
FEV, MARS = S.CHOIX_MOIS[1], S.CHOIX_MOIS[2]
verifie([c.name for c in S.CHOIX_MOIS[:3]] == ["janvier", "février", "mars"] and S.CHOIX_MOIS[11].value == 12
        and len(S.CHOIX_MOIS) == 12, "mois")


def anniv(qui, jour=None, mois=None):
    i = interaction(M[qui.id], GENERAL)
    if jour is None:
        asyncio.run(S.anniversaire_retirer(i))
    else:
        asyncio.run(S.anniversaire_ajouter(i, jour, mois))
    return i.response.messages


verifie(anniv(ALICE, 31, FEV) == [("😅 Le 31 février n'existe pas !", True)] and "anniversaires" not in lire(), lire())
verifie(anniv(ALICE, 29, FEV) == [("🎂 C'est noté : le 29 février ! NBot te le souhaitera dans <#505> ce jour-là.",
                                   True)], "29 février accepté")
verifie(anniv(BOB, 1, MARS) == [("🎂 C'est noté : le 1er mars ! NBot te le souhaitera dans <#505> ce jour-là.", True)],
        "1er mars")
verifie(anniv(CAROL) == [("Tu n'avais pas enregistré d'anniversaire.", True)], "rien à oublier")
anniv(CAROL, 28, FEV)
verifie(anniv(CAROL) == [("🗑️ C'est fait : NBot a oublié ton anniversaire.", True)], "oublié")
anniv(ERIN, 28, FEV)
anniv(DAVE, 28, FEV)
verifie(lire()["anniversaires"] == {"11": "02-29", "12": "03-01", "15": "02-28", "14": "02-28"}, lire())
parti = SERVEUR.membres.pop(DAVE.id)  # Dave a quitté le serveur
ANNIV.envois.clear()
ANNIV.messages.clear()


def fete(annee, mois, jour, heure=9):
    moment[0] = dt.datetime(annee, mois, jour, heure, 0)
    asyncio.run(S.souhaiter_anniversaires())


fete(2027, 2, 28, 8)
verifie(ANNIV.envois == [], "avant 9h : rien")
fete(2027, 2, 28)  # 2027 n'est pas bissextile : Alice (29 février) est fêtée le 28
verifie(ANNIV.envois == ["🎂 **Joyeux anniversaire** <@11> et <@15> ! Tout le serveur vous souhaite une journée "
                         "pleine d'aura 🗿🎉"], ANNIV.envois)
mentions = ANNIV.messages[-1].kw["allowed_mentions"]
verifie([m.id for m in mentions.users] == [11, 15] and mentions.everyone is False and mentions.roles is False, "pings")
verifie(lire()["anniversaires_fetes"] == "2027-02-28", lire())
fete(2027, 2, 28, 20)
S.etat.anniversaires_faits = None  # redémarrage
fete(2027, 2, 28, 21)
verifie(len(ANNIV.envois) == 1, "une seule fois par jour, même après un redémarrage")
fete(2028, 2, 28)
verifie(ANNIV.envois[-1] == "🎂 **Joyeux anniversaire** <@15> ! Tout le serveur te souhaite une journée pleine "
                            "d'aura 🗿🎉", ANNIV.envois[-1])
fete(2028, 2, 29)
verifie(ANNIV.envois[-1].startswith("🎂 **Joyeux anniversaire** <@11> !"), ANNIV.envois[-1])
fete(2028, 3, 1)
verifie(ANNIV.envois[-1].startswith("🎂 **Joyeux anniversaire** <@12> !"), ANNIV.envois[-1])
nb = len(ANNIV.envois)
fete(2028, 3, 2)
verifie(len(ANNIV.envois) == nb and lire()["anniversaires_fetes"] == "2028-03-02", "personne : pas de message")
ANNIV.panne = True
with contextlib.redirect_stdout(io.StringIO()):
    fete(2029, 3, 1)
verifie(lire()["anniversaires_fetes"] == "2028-03-02", "pas souhaité : nouvel essai plus tard")
ANNIV.panne = False
fete(2029, 3, 1, 10)
verifie(ANNIV.envois[-1].startswith("🎂 **Joyeux anniversaire** <@12> !")
        and lire()["anniversaires_fetes"] == "2029-03-01", ANNIV.envois[-1])
SERVEUR.membres[DAVE.id] = parti
verifie(S.date_anniversaire("12-25") == "25 décembre" and S.date_anniversaire("01-01") == "1er janvier", "dates")
print("14. anniversaires : OK")

# ── 15. /lfg et le bouton « Je viens » ──────────────────────────────────────
class Suite:  # interaction.followup
    def __init__(self):
        self.messages = []

    async def send(self, contenu, ephemeral=False, **kw):
        self.messages.append((contenu, ephemeral))


class PostLFG:
    def __init__(self, carte_lfg, age=0):
        self.embeds, self.reponses = [carte_lfg], []
        self.created_at = discord.utils.utcnow() - dt.timedelta(hours=age)

    async def reply(self, contenu, **kw):
        self.reponses.append((contenu, kw))


temps = [50_000.0]
S.monotonic = lambda: temps[0]
S.derniers_lfg.clear()
i = interaction(M[ALICE.id], GENERAL)
asyncio.run(S.commande_lfg(i, "LoL", 2))
verifie(i.response.messages == [("🎮 /lfg, c'est dans les salons de la section Gaming !", True)], i.response.messages)
i = interaction(M[ALICE.id], JEUX)
asyncio.run(S.commande_lfg(i, "LoL", 2, "ce soir 21h"))
envoi = i.response.kw[0]
lfg, vue = envoi["embed"], envoi["view"]
verifie(i.response.messages == [(None, False)] and envoi["allowed_mentions"].users is False, i.response.messages)
verifie(lfg.title == "🎮 LoL" and lfg.description == "<@11> cherche **2** joueurs\n🕒 ce soir 21h"
        and [(c.name, c.value) for c in lfg.fields] == [("👥 Équipe (1/3)", "<@11>")]
        and lfg.footer == "Clique sur « Je viens » pour rejoindre (re-clique pour te retirer) · ouvert 3 h", lfg.description)
bouton = vue.children[0]
verifie(vue.timeout is None and len(vue.children) == 1 and bouton.custom_id == "nbot:lfg" and bouton.label == "Je viens"
        and bouton.callback is S.clic_je_viens and not bouton.disabled
        and bouton.style == discord.ButtonStyle.success, vars(bouton))
temps[0] += 30
i = interaction(M[ALICE.id], JEUX)
asyncio.run(S.commande_lfg(i, "Valorant", 1))
verifie(i.response.messages == [("⏳ Attends encore 90 s avant une nouvelle recherche.", True)], i.response.messages)
for jeu, quand in (("LoL https://bit.ly/x", None), ("LoL", "@everyone ce soir"), ("discord.gg/abc", None),
                   ("LoL", "sur pornhub")):
    i = interaction(M[BOB.id], JEUX)
    asyncio.run(S.commande_lfg(i, jeu, 1, quand))
    verifie(i.response.messages == [("Pas de lien ni de @everyone dans une recherche 😉", True)], (jeu, quand))
i = interaction(M[BOB.id], JEUX)
asyncio.run(S.commande_lfg(i, "Valorant", 1))
verifie(i.response.kw[0]["embed"].description == "<@12> cherche **1** joueur"
        and i.response.kw[0]["embed"].fields[0].name == "👥 Équipe (1/2)", "refus sans attente pour Bob")

post = PostLFG(lfg)


def clic(qui, message=post):
    i = NS(user=M[qui.id], message=message, response=Reponse(), followup=Suite())
    asyncio.run(S.clic_je_viens(i))
    return i


def equipe(message=post):
    return message.embeds[0].fields[0].name, message.embeds[0].fields[0].value


i = clic(BOB)
verifie(i.response.modifs == [{"embed": lfg}] and equipe() == ("👥 Équipe (2/3)", "<@11>\n<@12>"), equipe())
i = clic(ALICE)
verifie(i.response.messages == [("😉 C'est ta recherche ! Elle reste ouverte 3 h.", True)] and not i.response.modifs,
        i.response.messages)
clic(BOB)
verifie(equipe() == ("👥 Équipe (1/3)", "<@11>"), "Bob se retire")
clic(BOB)
clic(CAROL)
verifie(equipe() == ("✅ Équipe complète (3/3)", "<@11>\n<@12>\n<@13>") and lfg.colour == 0x2ECC71, equipe())
verifie(len(post.reponses) == 1 and post.reponses[0][0] == "🎮 Équipe complète : <@11> <@12> <@13>, bonne game !"
        and post.reponses[0][1]["allowed_mentions"].users is True
        and post.reponses[0][1]["allowed_mentions"].everyone is False, post.reponses)
i = clic(DAVE)
verifie(i.response.messages == [("C'est complet, désolé !", True)] and equipe()[0].startswith("✅"), i.response.messages)
clic(CAROL)
verifie(equipe() == ("👥 Équipe (2/3)", "<@11>\n<@12>") and lfg.colour == 0x9B59B6 and len(post.reponses) == 1,
        "Carol part : la place se rouvre, sans nouveau ping")
vieux = PostLFG(discord.Embed(title="🎮 LoL", description="<@11> cherche **2** joueurs"), age=4)
vieux.embeds[0].add_field(name="👥 Équipe (1/3)", value="<@11>")
i = clic(DAVE, vieux)
verifie(len(i.response.modifs) == 1 and i.response.modifs[0]["view"].children[0].disabled
        and i.followup.messages == [("⌛ Cette recherche est terminée.", True)] and equipe(vieux)[1] == "<@11>",
        i.response.modifs)
casse = PostLFG(None)
casse.embeds = []
i = clic(DAVE, casse)
verifie(i.response.messages == [("Cette recherche n'est plus valable.", True)], i.response.messages)
S.etat.pret = False
i = interaction(M[CAROL.id], JEUX)
asyncio.run(S.commande_lfg(i, "LoL", 1))
verifie("démarre" in i.response.messages[0][0], i.response.messages)
S.etat.pret = True
print("15. /lfg : OK")

# ── 16. Veille et passage en ligne ──────────────────────────────────────────
appels_veille = []


def note(nom, plante=False):
    async def tache(*args):
        appels_veille.append(nom)
        if plante:
            raise RuntimeError("boum")
    return tache


vraies_taches = (S.changer_de_saison_si_besoin, S.gerer_defi_du_jour, S.souhaiter_anniversaires,
                 S.poster_mot_du_matin, S.compter_temps_de_jeu)
(S.changer_de_saison_si_besoin, S.gerer_defi_du_jour, S.souhaiter_anniversaires, S.poster_mot_du_matin,
 S.compter_temps_de_jeu) = (note("saison"), note("défi", plante=True), note("anniversaires"), note("matin"),
                            note("temps de jeu"))
with contextlib.redirect_stderr(io.StringIO()) as erreurs:
    asyncio.run(S.tour_de_veille())
(S.changer_de_saison_si_besoin, S.gerer_defi_du_jour, S.souhaiter_anniversaires, S.poster_mot_du_matin,
 S.compter_temps_de_jeu) = vraies_taches
verifie(appels_veille == ["saison", "défi", "anniversaires", "matin", "temps de jeu"]
        and "boum" in erreurs.getvalue(), appels_veille)
attentes, tours = [], []


async def fausse_attente(secondes):
    attentes.append(secondes)
    if len(attentes) > 3:
        raise asyncio.CancelledError


async def faux_tour():
    tours.append(1)


vrai_tour = S.tour_de_veille
S.asyncio.sleep, S.tour_de_veille = fausse_attente, faux_tour
try:
    asyncio.run(S.veiller())
except asyncio.CancelledError:
    pass
S.asyncio.sleep, S.tour_de_veille = vrai_sleep, vrai_tour
verifie(attentes == [60, 60, 60, 60] and len(tours) == 3, (attentes, tours))
try:
    S.vue_lfg()
    verifie(False, "une vue créée hors d'une fonction async aurait dû planter (comme discord.py)")
except RuntimeError:
    verifie(True, "")


async def fausse_veille():
    pass


vrai_veiller = S.veiller
S.veiller = fausse_veille
S.arbre.erreur = None
S.client.vues.clear()
S.etat.pret = False
sortie = []
S.print = lambda *a, **k: sortie.append(" ".join(map(str, a)))
asyncio.run(S.passer_en_ligne(SERVEUR, S.etat.roles, S.etat.salons, {S.SALON_CLASSEMENT: TABLEAU}))
del S.print
S.veiller = vrai_veiller
verifie(S.etat.pret and S.etat.guild is SERVEUR and S.etat.msg_classement is TABLEAU and S.etat.veille is not None,
        "en ligne")
verifie(len(S.client.vues) == 1 and S.client.vues[0].children[0].custom_id == "nbot:lfg", S.client.vues)
verifie(S.arbre.synchros[-1] is SERVEUR and all(c in sortie[-1] for c in ("/battle", "/aura", "/lfg", "/anniversaire")),
        sortie)
print("16. veille et démarrage en ligne : OK")

# ── 17. Mot du matin ────────────────────────────────────────────────────────
MATIN = Salon(506)
S.etat.salons[S.SALON_MATIN] = (MATIN, *config_du_salon(S.SALON_MATIN))
cfg_matin = config_du_salon(S.SALON_MATIN)
verifie(cfg_matin[0]["nom"] == "💬 DISCUSSIONS" and cfg_matin[1]["lecture_seule"], cfg_matin)
deja_cree = NS(name="☀・bonjour", id=77, category_id=None)  # Discord peut ôter le U+FE0F
verifie(S.SALON_MATIN == "☀️・happiness" and S.chercher([deja_cree], cfg_matin[1], set()) is deja_cree
        and not S.meme_nom(deja_cree.name, S.SALON_MATIN) and S.meme_nom("☀・happiness", S.SALON_MATIN),
        "l'ancien ☀️・bonjour est renommé, pas recréé à côté")
tout = len(S.PHRASES_MATIN) + len(S.CITATIONS_MATIN)
debut = dt.date(2026, 12, 15)
jours = [debut + dt.timedelta(days=k) for k in range(3 * tout)]
mots = [S.mot_du_jour(j) for j in jours]
verifie(all(m != n for m, n in zip(mots, mots[1:])), "jamais deux fois de suite la même")
trente_ans = [S.mot_du_jour(debut + dt.timedelta(days=k)) for k in range(365 * 30)]
verifie(all(m != n for m, n in zip(trente_ans, trente_ans[1:])), "pas de doublon entre deux tours")
titres = [S.texte_matin(debut + dt.timedelta(days=k)).split("\n")[0] for k in range(14)]
verifie("Bon courage pour cette journée !" in S.SALUTS_MATIN
        and {f"☀️ **{s}**" for s in S.SALUTS_MATIN} == set(titres)
        and all(a != b for a, b in zip(titres, titres[1:]))
        and not any(nom in titre for titre in titres
                    for nom in ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")),
        titres)  # Nactimel : « Bon courage pour cette journée ! », pas « Bonjour et bon mercredi… »
verifie(not any("ourage" in p for p in S.PHRASES_MATIN), "le titre dit déjà « bon courage »")
tour0 = [S.mot_du_jour(dt.date.fromordinal(o)) for o in range((debut.toordinal() // tout) * tout,
                                                              (debut.toordinal() // tout + 1) * tout)]
verifie(len(set(tour0)) == tout, "toutes passent avant qu'une revienne")
verifie(all(len(p) < 400 for p in S.PHRASES_MATIN) and all(a for _, a in S.CITATIONS_MATIN), "phrases")
ecrire({"saison": "2026-12", "scores": {}, "palmares": []})
S.etat.matin_fait = None
S.MEMBRE_DU_JOUR = False  # d'abord le message seul ; le membre du jour est vérifié plus bas


def matin(annee, mois, jour, heure, minute=0):
    moment[0] = dt.datetime(annee, mois, jour, heure, minute)
    asyncio.run(S.poster_mot_du_matin())


matin(2026, 12, 15, 5, 59)
verifie(MATIN.envois == [], "avant 6h : rien")
matin(2026, 12, 15, 6, 0)  # un mardi
phrase, auteur = S.mot_du_jour(dt.date(2026, 12, 15))
verifie(MATIN.envois == [S.texte_matin(dt.date(2026, 12, 15))]
        and MATIN.envois[0].startswith("☀️ **") and MATIN.envois[0].endswith(f"> {phrase}" if not auteur
                                                                         else f"> — *{auteur}*")
        and MATIN.messages[0].kw["allowed_mentions"].users is False and MATIN.messages[0].kw["silent"],
        MATIN.envois)
verifie(lire()["matin_fait"] == "2026-12-15", lire())
matin(2026, 12, 15, 7, 0)
S.etat.matin_fait = None  # redémarrage
matin(2026, 12, 15, 8, 0)
verifie(len(MATIN.envois) == 1, "une seule fois par jour, même après un redémarrage")
matin(2026, 12, 21, 13, 0)  # NBot revient après midi : pas de « bonjour » l'après-midi
verifie(len(MATIN.envois) == 1, "pas de rattrapage après midi")
matin(2026, 12, 21, 11, 30)  # lundi, rattrapé le matin
verifie(MATIN.envois[-1] == S.texte_matin(dt.date(2026, 12, 21)), MATIN.envois[-1])
cite = next(j for j in jours if S.mot_du_jour(j)[1])
verifie(f"> — *{S.mot_du_jour(cite)[1]}*" in S.texte_matin(cite), S.texte_matin(cite))
MATIN.panne = True
with contextlib.redirect_stdout(io.StringIO()):
    matin(2026, 12, 22, 6, 0)
verifie(lire()["matin_fait"] == "2026-12-21", "pas posté : nouvel essai une minute plus tard")
MATIN.panne = False
matin(2026, 12, 22, 6, 1)
verifie(len(MATIN.envois) == 3 and lire()["matin_fait"] == "2026-12-22", MATIN.envois)
S.MOT_DU_MATIN = False
matin(2026, 12, 23, 6, 0)
verifie(len(MATIN.envois) == 3, "désactivé")
S.MOT_DU_MATIN = True
vrais_saluts, vraies_phrases, vraies_citations = S.SALUTS_MATIN, S.PHRASES_MATIN, S.CITATIONS_MATIN
S.SALUTS_MATIN = []
verifie(S.texte_matin(debut).startswith("☀️ **Bon courage pour cette journée !**"), "liste de titres vide")
S.PHRASES_MATIN, S.CITATIONS_MATIN = [], []
matin(2026, 12, 24, 6, 0)
verifie(len(MATIN.envois) == 3, "listes vides : rien, sans planter")
S.SALUTS_MATIN, S.PHRASES_MATIN, S.CITATIONS_MATIN = vrais_saluts, vraies_phrases, vraies_citations

# Le membre du jour : « ✨ @X est incroyable ! » sous la phrase
S.MEMBRE_DU_JOUR = True
verifie(all("{membre}" in c for c in S.COMPLIMENTS_MATIN) and S.MATIN_SILENCIEUX, S.COMPLIMENTS_MATIN)
cache = M[ERIN.id]  # ne voit pas le salon
MATIN.permissions_for = lambda m: NS(view_channel=m is not cache)
SERVEUR.membres[UN_BOT.id] = Membre(UN_BOT)
nouveau = Membre(NS(id=99, bot=False, mention="<@99>"))
nouveau.pending = True  # n'a pas encore accepté les règles
SERVEUR.membres[99] = nouveau
eligibles = {g.id for g in (ALICE, BOB, CAROL, DAVE, FRANK, GINA)}
ecrire({"saison": "2026-12", "scores": {}, "palmares": []})
MATIN.envois.clear()
MATIN.messages.clear()
S.etat.matin_fait = None
tagues, depart = [], dt.date(2027, 1, 4)


def jours_de_matin(nombre):
    for _ in range(nombre):
        jour = depart + dt.timedelta(days=len(tagues))
        avant = len(MATIN.messages)
        matin(jour.year, jour.month, jour.day, 6, 0)
        envoye = MATIN.messages[-1]
        qui = envoye.kw["allowed_mentions"].users
        verifie(len(MATIN.messages) == avant + 1 and len(qui) == 1 and envoye.kw["silent"] is True
                and envoye.kw["allowed_mentions"].everyone is False and envoye.kw["allowed_mentions"].roles is False
                and envoye.content == S.texte_matin(jour, qui[0])
                and envoye.content.split("\n")[-1].startswith(f"✨ {qui[0].mention}"), envoye.content)
        tagues.append(qui[0].id)


jours_de_matin(4 * len(eligibles))
n = len(eligibles)
verifie(all(set(tagues[i:i + n]) == eligibles for i in range(0, 4 * n, n)), tagues)  # tout le monde, un tour à la fois
verifie(all(a != b for a, b in zip(tagues, tagues[1:])), "jamais deux jours de suite la même personne")
verifie(lire()["matin_tagues"] == tagues[-n:], lire().get("matin_tagues"))
frank = SERVEUR.membres.pop(FRANK.id)  # Frank quitte le serveur
jours_de_matin(n - 1)
verifie(set(tagues[-(n - 1):]) == eligibles - {FRANK.id} and all(a != b for a, b in zip(tagues, tagues[1:])), tagues)
SERVEUR.membres[FRANK.id] = frank
compte_tour = lire()["matin_tagues"]
MATIN.panne = True
with contextlib.redirect_stdout(io.StringIO()):
    matin(2027, 3, 1, 6, 0)
verifie(lire()["matin_tagues"] == compte_tour and lire()["matin_fait"] != "2027-03-01", "panne : rien de compté")
MATIN.panne = False
MATIN.permissions_for = lambda m: NS(view_channel=False)  # personne ne voit le salon
matin(2027, 3, 1, 6, 1)
verifie("✨" not in MATIN.envois[-1] and MATIN.messages[-1].kw["allowed_mentions"].users is False
        and lire()["matin_tagues"] == compte_tour and lire()["matin_fait"] == "2027-03-01", MATIN.envois[-1])
MATIN.permissions_for = lambda m: NS(view_channel=True)
donnees_cassees = lire()
donnees_cassees["matin_tagues"] = "n'importe quoi"
ecrire(donnees_cassees)
matin(2027, 3, 2, 6, 0)
verifie("✨ <@" in MATIN.envois[-1] and len(lire()["matin_tagues"]) == 1, "aura.json abîmé : on repart à zéro")
S.MEMBRE_DU_JOUR = False
matin(2027, 3, 3, 6, 0)
verifie("✨" not in MATIN.envois[-1] and MATIN.messages[-1].kw["allowed_mentions"].users is False, "désactivé")
S.MEMBRE_DU_JOUR = True
vrais_compliments = S.COMPLIMENTS_MATIN
S.COMPLIMENTS_MATIN = ["Merci d'être là !"]
verifie(S.texte_matin(depart, M[ALICE.id]).endswith("\n\n✨ <@11> Merci d'être là !"), "compliment sans {membre}")
S.COMPLIMENTS_MATIN = []
verifie(S.texte_matin(depart, M[ALICE.id]).endswith("\n\n✨ <@11> est incroyable !"), "liste vide")
S.COMPLIMENTS_MATIN = vrais_compliments
del SERVEUR.membres[UN_BOT.id], SERVEUR.membres[99], MATIN.permissions_for
print("17. mot du matin : OK")

# ── 18. Concours de temps de jeu ──────────────────────────────────────────
AUTRES = Salon(507)
S.etat.salons[S.SALON_TEMPS_DE_JEU] = (AUTRES, *config_du_salon(S.SALON_TEMPS_DE_JEU))
JOUE = discord.ActivityType.playing


def joue(*noms, type_=JOUE):
    return tuple(NS(type=type_, name=nom) for nom in noms)


verifie(S.jeu_en_cours(NS(activities=joue("Minecraft"))) == "Minecraft"
        and S.jeu_en_cours(NS(activities=(NS(type=discord.ActivityType.listening, name="Spotify"),)
                                         + joue("Valorant"))) == "Valorant"
        and S.jeu_en_cours(NS(activities=joue("Spotify", type_=discord.ActivityType.listening))) is None
        and S.jeu_en_cours(NS(activities=())) is None and S.jeu_en_cours(NS()) is None, "jeu en cours")
verifie([S.duree_lisible(s) for s in (59, 60, 45 * 60, 3600, 3900, 79 * 3600 + 30 * 60)]
        == ["0 min", "1 min", "45 min", "1 h", "1 h 05 min", "79 h 30 min"], "durées")
verifie(S.TEMPS_DE_JEU_HEURE == 18  # Nactimel : « ca reset à 18h tous les jours »
        and S.periode_de(dt.datetime(2026, 12, 30, 17, 59)) == "2026-12-29"
        and S.periode_de(dt.datetime(2026, 12, 30, 18, 0)) == "2026-12-30"
        and S.periode_de(dt.datetime(2027, 1, 1, 0, 30)) == "2026-12-31"
        and S.texte_periode("2026-12-29") == "du 29 décembre 18 h au 30 décembre 18 h"
        and S.texte_periode("2026-12-31") == "du 31 décembre 18 h au 1er janvier 18 h"
        and S.texte_periode("n'importe quoi") == "du jour", S.texte_periode("2026-12-29"))
quand = {}
for h in ((2026, 12, 30, 10, 0), (2026, 12, 30, 17, 59), (2026, 12, 30, 18, 0), (2026, 12, 30, 23, 0),
          (2026, 12, 31, 0, 30)):
    moment[0] = dt.datetime(*h)
    quand[h[2:4]] = S.prochain_podium()
verifie(quand == {(30, 10): "aujourd'hui à 18 h", (30, 17): "aujourd'hui à 18 h", (30, 18): "demain à 18 h",
                  (30, 23): "demain à 18 h", (31, 0): "aujourd'hui à 18 h"}, quand)

# Le relevé de chaque minute
for m in M.values():
    m.activities = ()
SERVEUR.membres[UN_BOT.id] = Membre(UN_BOT)
SERVEUR.membres[UN_BOT.id].activities = joue("Minecraft")  # les bots ne comptent pas
M[ALICE.id].activities = joue("Minecraft")
M[BOB.id].activities = (NS(type=discord.ActivityType.listening, name="Spotify"),)  # musique : pas un jeu
M[CAROL.id].activities = joue("Fortnite")  # elle s'est retirée du concours
ecrire({"saison": "2026-12", "scores": {}, "palmares": [], "temps_de_jeu_exclus": [CAROL.id]})
S.etat.releve_jeux = None


def releve(annee, mois, jour, heure, minute=0, seconde=0):
    moment[0] = dt.datetime(annee, mois, jour, heure, minute, seconde)
    asyncio.run(S.compter_temps_de_jeu())


def fiches():
    return lire().get("temps_de_jeu", {}).get("joueurs", {})


releve(2026, 12, 29, 20, 0)  # premier relevé après le démarrage : rien à compter encore
verifie(fiches() == {} and "temps_de_jeu" not in lire(), lire())
releve(2026, 12, 29, 20, 1)
verifie(fiches() == {str(ALICE.id): {"secondes": 60, "jeux": {"Minecraft": 60}}}
        and lire()["temps_de_jeu"]["periode"] == "2026-12-29", lire())
M[ALICE.id].activities = joue("Valorant")
M[BOB.id].activities = joue("Rocket League")
releve(2026, 12, 29, 20, 2, 1)
verifie(fiches() == {str(ALICE.id): {"secondes": 121, "jeux": {"Minecraft": 60, "Valorant": 61}},
                     str(BOB.id): {"secondes": 61, "jeux": {"Rocket League": 61}}}, fiches())
releve(2026, 12, 29, 20, 30)  # 28 minutes sans relevé : NBot était éteint, ça ne compte pas
releve(2026, 12, 29, 20, 31)
verifie(fiches()[str(ALICE.id)]["secondes"] == 181 and fiches()[str(BOB.id)]["secondes"] == 121, fiches())
S.intents.presences = False  # option pas activée : rien n'est compté
releve(2026, 12, 29, 20, 32)
verifie(fiches()[str(ALICE.id)]["secondes"] == 181, "sans PRESENCE INTENT")
S.intents.presences = True

# /temps-de-jeu : le classement en cours (rien que pour soi), se retirer, revenir
i = interaction(M[BOB.id], AUTRES)
asyncio.run(S.commande_temps_de_jeu(i))
texte, prive = i.response.messages[0]
verifie(prive and i.response.kw[0]["allowed_mentions"].users is False
        and texte.startswith("🎮 **Temps de jeu du 29 décembre 18 h au 30 décembre 18 h**")
        and "Le podium sera annoncé demain à 18 h dans " in texte
        and f"🥇 {ALICE.mention} : 3 min (2 jeux différents)" in texte
        and f"🥈 {BOB.mention} : 2 min (1 jeu)" in texte and "Toi : 2e avec 2 min." in texte
        and AUTRES.mention in texte and CAROL.mention not in texte, texte)
i = interaction(M[DAVE.id], AUTRES)
asyncio.run(S.commande_temps_de_jeu(i))
verifie("Toi : pas encore de temps de jeu" in i.response.messages[0][0], i.response.messages[0][0])
i = interaction(M[BOB.id], AUTRES)
asyncio.run(S.commande_temps_de_jeu(i, NS(value="non")))  # comme un Choice de discord.py
verifie(i.response.messages[0][1] and BOB.id in lire()["temps_de_jeu_exclus"]
        and str(BOB.id) not in fiches(), lire())
releve(2026, 12, 29, 20, 33)
verifie(str(BOB.id) not in fiches(), "retiré : plus compté")
i = interaction(M[BOB.id], AUTRES)
asyncio.run(S.commande_temps_de_jeu(i))
verifie("Tu ne participes pas" in i.response.messages[0][0], i.response.messages[0][0])
i = interaction(M[BOB.id], AUTRES)
asyncio.run(S.commande_temps_de_jeu(i, "oui"))
releve(2026, 12, 29, 20, 34)
verifie(lire()["temps_de_jeu_exclus"] == [CAROL.id] and fiches()[str(BOB.id)]["secondes"] == 60, lire())
S.intents.presences = False
i = interaction(M[BOB.id], AUTRES)
asyncio.run(S.commande_temps_de_jeu(i))
verifie("en pause" in i.response.messages[0][0] and i.response.messages[0][1], i.response.messages)
S.intents.presences = True

# À 18 h : le podium des dernières 24 h, sans ping, puis on repart de zéro
heures = {ALICE.id: 79 * 3600 + 30 * 60, BOB.id: 40 * 3600 + 10 * 60, DAVE.id: 12 * 3600 + 5 * 60,
          ERIN.id: 3 * 3600, FRANK.id: 45 * 60, GINA.id: 20 * 60, CAROL.id: 99 * 3600, 4242: 50 * 3600}
concours_fini = {"periode": "2026-12-29", "joueurs": {
    str(qui): {"secondes": s, "jeux": {"Minecraft": s} if qui != ALICE.id else {"Minecraft": 1, "Valorant": s - 1}}
    for qui, s in heures.items()}}
concours_fini["joueurs"]["777"] = {"secondes": 30, "jeux": {"Tetris": 30}}  # moins d'une minute
donnees = lire()
donnees["temps_de_jeu"] = concours_fini
ecrire(donnees)
releve(2026, 12, 30, 17, 59)
verifie(AUTRES.envois == [] and lire()["temps_de_jeu"]["periode"] == "2026-12-29", "pas avant 18 h")
AUTRES.panne = True
with contextlib.redirect_stdout(io.StringIO()):
    releve(2026, 12, 30, 18, 0)
verifie(AUTRES.envois == [] and lire()["temps_de_jeu"]["periode"] == "2026-12-29", "panne : on réessaie")
AUTRES.panne = False
releve(2026, 12, 30, 18, 1)
annonce = AUTRES.envois[-1]
verifie(len(AUTRES.envois) == 1 and AUTRES.messages[-1].kw["allowed_mentions"].users is False
        and annonce.startswith("🎮 **Concours de temps de jeu : les résultats du jour !**\n"
                               "*(du 29 décembre 18 h au 30 décembre 18 h)*\n\n🏆 ")
        and f"🏆 {ALICE.mention} gagne avec **79 h 30 min** de jeu (2 jeux différents) !" in annonce
        and f"🥈 {BOB.mention} : 40 h 10 min (1 jeu)" in annonce and f"🥉 {DAVE.mention} : 12 h 05 min" in annonce
        and f"4. {ERIN.mention} : 3 h" in annonce and f"5. {FRANK.mention} : 45 min" in annonce
        and GINA.mention not in annonce  # le podium s'arrête à TEMPS_DE_JEU_PODIUM
        and CAROL.mention not in annonce and "<@4242>" not in annonce and "<@777>" not in annonce
        and annonce.endswith("Un nouveau classement commence, résultats demain à 18 h ! "
                             "Tape /temps-de-jeu pour voir qui est en tête."), annonce)
verifie(lire()["temps_de_jeu"] == {"periode": "2026-12-30", "joueurs": {}}, lire()["temps_de_jeu"])
releve(2026, 12, 30, 18, 2)
verifie(len(AUTRES.envois) == 1 and fiches()[str(ALICE.id)]["secondes"] == 60, "une seule annonce")
for m in M.values():
    m.activities = ()
releve(2026, 12, 31, 18, 0)  # le lendemain à 18 h : seulement 1 min d'Alice
verifie(len(AUTRES.envois) == 2 and "gagne avec **1 min** de jeu (1 jeu)" in AUTRES.envois[-1], AUTRES.envois[-1])
releve(2027, 1, 1, 18, 0)  # personne n'a joué : pas d'annonce
verifie(len(AUTRES.envois) == 2 and lire()["temps_de_jeu"]["periode"] == "2027-01-01", "rien à annoncer")
donnees = lire()
donnees["temps_de_jeu"] = "abîmé"
ecrire(donnees)
releve(2027, 1, 1, 18, 1)
M[ALICE.id].activities = joue("Minecraft")
releve(2027, 1, 1, 18, 2)
verifie(len(AUTRES.envois) == 2 and lire()["temps_de_jeu"] == {
    "periode": "2027-01-01", "joueurs": {str(ALICE.id): {"secondes": 60, "jeux": {"Minecraft": 60}}}},
    "aura.json abîmé : on repart à zéro, sans planter")
M[ALICE.id].activities = ()
# Le concours de l'ancienne formule (à la semaine) devient celui de la veille : podium tout de suite
donnees = lire()
donnees["temps_de_jeu"] = {"semaine": "2026-W53", "joueurs": {str(ALICE.id): {"secondes": 7200, "jeux": {"LoL": 7200}}}}
ecrire(donnees)
releve(2027, 1, 2, 18, 35)
verifie(len(AUTRES.envois) == 3 and "*(du 1er janvier 18 h au 2 janvier 18 h)*" in AUTRES.envois[-1]
        and f"🏆 {ALICE.mention} gagne avec **2 h** de jeu (1 jeu) !" in AUTRES.envois[-1]
        and lire()["temps_de_jeu"] == {"periode": "2027-01-02", "joueurs": {}}, AUTRES.envois[-1])
del SERVEUR.membres[UN_BOT.id]

# Le démarrage : sans PRESENCE INTENT activé, NBot se reconnecte sans (au lieu de s'arrêter)
class FauxClient:
    def __init__(self):
        self.connexions, self._connection = [], NS(_intents=S.intents)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *erreur):
        return False

    async def login(self, token):
        self.token = token

    async def connect(self):
        self.connexions.append(S.intents.presences)
        if S.intents.presences or not S.intents.members:
            raise discord.PrivilegedIntentsRequired()


vrai_client, S.client = S.client, FauxClient()
with contextlib.redirect_stdout(io.StringIO()) as sortie:
    asyncio.run(S.demarrer("jeton"))
verifie(S.client.connexions == [True, False] and S.intents.presences is False and S.client.token == "jeton"
        and "PRESENCE INTENT" in sortie.getvalue(), S.client.connexions)
S.client, S.intents.members = FauxClient(), False  # s'il manque SERVER MEMBERS : on s'arrête avec le message
try:
    asyncio.run(S.demarrer("jeton"))
    verifie(False, "aurait dû s'arrêter")
except discord.PrivilegedIntentsRequired:
    verifie(S.client.connexions == [False], S.client.connexions)
S.client, S.intents.members, S.intents.presences = vrai_client, True, True
print("18. concours de temps de jeu : OK")
print(f"\nTout est bon : {compte} vérifications.")
