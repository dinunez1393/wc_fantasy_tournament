# Module containing common translation messages and its respective indicators
from enum import Enum, auto
from django.utils.translation import gettext_lazy as _


class MsgIndicator(Enum):
    """Enum class for common translation messages."""
    SITE_TITLE = auto()
    HOME = auto()
    WELCOME = auto()
    PLAY = auto()
    RULES = auto()
    LOGIN = auto()
    LOGOUT = auto()
    USERNAME = auto()
    PASSWORD = auto()
    PASSWORD_CONFIRM = auto()
    REGISTER = auto()
    ACCOUNT = auto()
    FIRST_NAME = auto()
    LAST_NAME = auto()
    SAVE = auto()
    GROUP_STAGE = auto()
    KNOCKOUT_STAGE = auto()
    ET = auto()
    PK = auto()


# Translation Messages
TRANS_MSG = {
    MsgIndicator.SITE_TITLE: _("2026 - Fantasy Tournament"),
    MsgIndicator.HOME: _("Home"),
    MsgIndicator.WELCOME: _("Welcome"),
    MsgIndicator.PLAY: _("Play"),
    MsgIndicator.RULES: _("Rules"),
    MsgIndicator.LOGIN: _("Log in"),
    MsgIndicator.LOGOUT: _("Log out"),
    MsgIndicator.USERNAME: _("Username"),
    MsgIndicator.PASSWORD: _("Password"),
    MsgIndicator.PASSWORD_CONFIRM: _("Password Confirmation"),
    MsgIndicator.REGISTER: _("Register"),
    MsgIndicator.ACCOUNT: _("Account"),
    MsgIndicator.FIRST_NAME: _("First Name"),
    MsgIndicator.LAST_NAME: _("Last Name"),
    MsgIndicator.SAVE: _("Save"),
    MsgIndicator.GROUP_STAGE: _("Group Stage"),
    MsgIndicator.KNOCKOUT_STAGE: _("Knockout Stage"),
    MsgIndicator.ET: _("Extra Time"),
    MsgIndicator.PK: _("Penalty Kicks"),
}
