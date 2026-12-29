"""Faux discord.py minimal, juste pour tester setup_serveur.py hors ligne (aucun appel réseau).
Les valeurs des permissions sont celles de Discord ; l'ordre des rôles est testé à part."""
import datetime as _dt
import enum as _enum

PERMS = {
    'create_instant_invite': 0, 'kick_members': 1, 'ban_members': 2, 'administrator': 3,
    'manage_channels': 4, 'manage_guild': 5, 'add_reactions': 6, 'view_audit_log': 7,
    'priority_speaker': 8, 'stream': 9, 'view_channel': 10, 'send_messages': 11,
    'send_tts_messages': 12, 'manage_messages': 13, 'embed_links': 14, 'attach_files': 15,
    'read_message_history': 16, 'mention_everyone': 17, 'use_external_emojis': 18,
    'view_guild_insights': 19, 'connect': 20, 'speak': 21, 'mute_members': 22,
    'deafen_members': 23, 'move_members': 24, 'use_voice_activation': 25, 'change_nickname': 26,
    'manage_nicknames': 27, 'manage_roles': 28, 'manage_webhooks': 29, 'manage_expressions': 30,
    'use_application_commands': 31, 'request_to_speak': 32, 'manage_events': 33,
    'manage_threads': 34, 'create_public_threads': 35, 'create_private_threads': 36,
    'use_external_stickers': 37, 'send_messages_in_threads': 38, 'use_embedded_activities': 39,
    'moderate_members': 40, 'use_soundboard': 42, 'create_expressions': 43, 'create_events': 44,
    'use_external_sounds': 45, 'send_voice_messages': 46, 'send_polls': 49, 'use_external_apps': 50,
}


class _Flags:
    _NOMS = {}

    def __init__(self, value=0, **kw):
        object.__setattr__(self, 'value', value)
        for k, v in kw.items():
            if k not in self._NOMS:
                raise TypeError(f'{k!r} is not a valid flag name.')
            setattr(self, k, v)

    def __getattr__(self, nom):
        if nom in self._NOMS:
            return bool(self.value >> self._NOMS[nom] & 1)
        raise AttributeError(nom)

    def __setattr__(self, nom, v):
        if nom == 'value':
            object.__setattr__(self, 'value', v)
            return
        if nom not in self._NOMS:
            raise AttributeError(nom)
        bit = 1 << self._NOMS[nom]
        object.__setattr__(self, 'value', self.value | bit if v else self.value & ~bit)

    def __eq__(self, autre):
        return isinstance(autre, self.__class__) and autre.value == self.value

    def __ne__(self, autre):
        return not self == autre

    __hash__ = None

    def __or__(self, autre):
        return self.__class__(self.value | autre.value)

    def actifs(self):
        return {n for n in self._NOMS if getattr(self, n)}

    def __repr__(self):
        return f'<{self.__class__.__name__} {sorted(self.actifs())}>'


class Permissions(_Flags):
    _NOMS = PERMS

    @classmethod
    def none(cls):
        return cls(0)


class AutoModPresets(_Flags):
    _NOMS = {'profanity': 0, 'sexual_content': 1, 'slurs': 2}


class PermissionOverwrite:
    def __init__(self, **kw):
        self._v = {}
        self.update(**kw)

    def update(self, **kw):
        for k, v in kw.items():
            if k not in PERMS:
                raise TypeError(k)
            if v is None:
                self._v.pop(k, None)
            else:
                self._v[k] = v

    def pair(self):
        autorise, refuse = Permissions(), Permissions()
        for k, v in self._v.items():
            setattr(autorise if v else refuse, k, True)
        return autorise, refuse

    @classmethod
    def from_pair(cls, autorise, refuse):
        po = cls()
        for k in PERMS:
            if getattr(autorise, k):
                po._v[k] = True
            elif getattr(refuse, k):
                po._v[k] = False
        return po


class Colour:
    def __init__(self, value):
        self.value = value

    def __eq__(self, autre):
        return isinstance(autre, Colour) and autre.value == self.value

    def __ne__(self, autre):
        return not self == autre

    __hash__ = None


class Intents:
    members = False
    message_content = False
    presences = False

    @classmethod
    def default(cls):
        return cls()


class Client:
    def __init__(self, intents=None, max_messages=None):
        self.user = type('Utilisateur', (), {'name': 'NBot', 'id': 999})()
        self.guilds = []
        self.vues = []

    def add_view(self, view, *, message_id=None):
        if not view.is_persistent():  # comme discord.py : timeout None et custom_id partout
            raise ValueError('View is not persistent.')
        self.vues.append(view)

    def event(self, fonction):
        return fonction

    def run(self, *a, **k):
        raise RuntimeError('pas de connexion dans les tests')

    async def close(self):
        pass


class HTTPException(Exception):
    def __init__(self, text=''):
        super().__init__(text)
        self.text = text


class Forbidden(HTTPException):
    pass


class LoginFailure(Exception):
    pass


class PrivilegedIntentsRequired(Exception):
    pass


class TextChannel:
    pass


class VoiceChannel:
    pass


class CategoryChannel:
    pass


class ActivityType(_enum.Enum):
    unknown = -1
    playing = 0
    streaming = 1
    listening = 2
    watching = 3
    custom = 4
    competing = 5


class ContentFilter(_enum.Enum):
    disabled = 0
    no_role = 1
    all_members = 2


class VerificationLevel(_enum.Enum):
    none = 0
    low = 1
    medium = 2
    high = 3
    highest = 4


class AutoModRuleTriggerType(_enum.Enum):
    keyword = 1
    harmful_link = 2
    spam = 3
    keyword_preset = 4
    mention_spam = 5
    member_profile = 6


class AutoModRuleEventType(_enum.Enum):
    message_send = 1


class AutoModTrigger:
    def __init__(self, *, type=None, keyword_filter=None, presets=None, allow_list=None,
                 mention_limit=None, regex_patterns=None, mention_raid_protection=None):
        if type is None:
            raise ValueError('type manquant (le script le donne toujours)')
        self.type = type
        self.keyword_filter = keyword_filter if keyword_filter is not None else []
        self.presets = presets if presets is not None else AutoModPresets()
        self.allow_list = allow_list if allow_list is not None else []
        self.mention_limit = mention_limit or 0
        self.regex_patterns = regex_patterns if regex_patterns is not None else []
        self.mention_raid_protection = bool(mention_raid_protection)


class AutoModRuleAction:
    def __init__(self, *, type=None, channel_id=None, duration=None, custom_message=None):
        self.channel_id, self.duration, self.custom_message = channel_id, duration, custom_message


class AllowedMentions:
    def __init__(self, *, everyone=True, users=True, roles=True, replied_user=True):
        self.everyone, self.users, self.roles, self.replied_user = everyone, users, roles, replied_user

    @classmethod
    def none(cls):
        return cls(everyone=False, users=False, roles=False, replied_user=False)


class AuditLogAction(_enum.Enum):
    kick = 20
    ban = 22
    unban = 23
    member_role_update = 25
    channel_create = 10
    channel_delete = 12
    role_create = 30
    role_delete = 32
    role_update = 31
    message_delete = 72


class utils:
    @staticmethod
    def get(elements, **attrs):
        return next((e for e in elements if all(getattr(e, k) == v for k, v in attrs.items())), None)

    @staticmethod
    def utcnow():
        return _dt.datetime.now(_dt.timezone.utc)


# ── Ajouts pour la version « plan B » du script ──
class NotificationLevel(_enum.Enum):
    all_messages = 0
    only_mentions = 1


class OnboardingPromptType(_enum.Enum):
    multiple_choice = 0
    dropdown = 1


class OnboardingMode(_enum.Enum):
    default = 0
    advanced = 1


class OnboardingPromptOption:
    def __init__(self, *, title, emoji=None, description=None, roles=None, channels=None):
        self.title, self.emoji, self.description = title, emoji, description
        self.roles, self.channels = list(roles or []), list(channels or [])


class OnboardingPrompt:
    def __init__(self, *, type, title, options, single_select=True, required=True, in_onboarding=True):
        self.type, self.title, self.options = type, title, options
        self.single_select, self.required, self.in_onboarding = single_select, required, in_onboarding


# ── Ajouts pour /battle (app_commands) ──
class Interaction:
    pass


class Member:
    pass


class _Choice:
    def __init__(self, *, name, value):
        self.name, self.value = name, value

    def __class_getitem__(cls, item):
        return cls


class _CommandTree:
    def __init__(self, client):
        self.client, self.commandes, self.copies, self.synchros = client, {}, [], []
        self.erreur = None

    def command(self, *, name, description):
        assert len(description) <= 100, description
        def decorateur(fonction):
            self.commandes[name] = fonction
            fonction.description_discord = description
            return fonction
        return decorateur

    def add_command(self, commande):
        assert commande.name not in self.commandes, commande.name
        self.commandes[commande.name] = commande

    def copy_global_to(self, *, guild):
        self.copies.append(guild)

    async def sync(self, *, guild=None):
        if self.erreur:
            raise self.erreur
        self.synchros.append(guild)
        return list(self.commandes)


def _decorateur_options(**options):
    def decorateur(fonction):
        fonction.__dict__.setdefault("options_discord", []).append(options)
        return fonction
    return decorateur


class _Group:
    def __init__(self, *, name, description):
        assert len(description) <= 100, description
        self.name, self.description, self.commandes = name, description, {}

    def command(self, *, name, description):
        assert len(description) <= 100, description
        def decorateur(fonction):
            self.commandes[name] = fonction
            fonction.description_discord = description
            return fonction
        return decorateur


class _Range:
    def __class_getitem__(cls, item):  # Range[int, 1, 9] → int (seulement pour l'annotation)
        return item[0]


class app_commands:  # noqa: N801  (imite le module discord.app_commands)
    CommandTree = _CommandTree
    Choice = _Choice
    Group = _Group
    Range = _Range
    describe = staticmethod(_decorateur_options)
    rename = staticmethod(_decorateur_options)
    choices = staticmethod(_decorateur_options)


# ── Ajouts pour /aura, /lfg, /anniversaire, défi du jour ──
import asyncio as _asyncio


class Object:
    def __init__(self, id):
        self.id = id


class _Champ:
    def __init__(self, name, value, inline):
        assert 0 < len(name) <= 256 and 0 < len(value) <= 1024, (name, value)
        self.name, self.value, self.inline = name, value, inline


class Embed:
    def __init__(self, *, title=None, description=None, colour=None, color=None):
        assert title is None or len(title) <= 256, title
        assert description is None or len(description) <= 4096, description
        self.title, self.description = title, description
        self.colour = colour if colour is not None else color
        self.fields, self.thumbnail, self.footer = [], None, None

    def add_field(self, *, name, value, inline=True):
        self.fields.append(_Champ(name, value, inline))
        return self

    def set_field_at(self, index, *, name, value, inline=True):
        self.fields[index] = _Champ(name, value, inline)
        return self

    def set_thumbnail(self, *, url):
        self.thumbnail = url
        return self

    def set_footer(self, *, text=None, icon_url=None):
        assert text is None or len(text) <= 2048
        self.footer = text
        return self


class ButtonStyle(_enum.Enum):
    primary = 1
    secondary = 2
    success = 3
    danger = 4
    link = 5


class _Button:
    def __init__(self, *, style=ButtonStyle.secondary, label=None, disabled=False, custom_id=None,
                 url=None, emoji=None, row=None):
        assert custom_id is None or len(custom_id) <= 100
        self.style, self.label, self.disabled, self.custom_id = style, label, disabled, custom_id
        self.url, self.emoji = url, emoji

    async def callback(self, interaction):
        pass


class _View:
    def __init__(self, *, timeout=180.0):
        _asyncio.get_running_loop()  # comme les discord.py 2.x récents : à créer dans une fonction async
        self.timeout, self.children = timeout, []

    def add_item(self, item):
        self.children.append(item)
        return self

    def is_persistent(self):
        return self.timeout is None and all(item.custom_id for item in self.children)


class ui:  # noqa: N801  (imite le module discord.ui)
    View = _View
    Button = _Button
