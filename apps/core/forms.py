from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext as _
from .models import User, Invitee
from utils.common_translations import MsgIndicator, TRANS_MSG


class LoginForm(AuthenticationForm):
    username = forms.CharField(label=TRANS_MSG.get(MsgIndicator.USERNAME))
    password = forms.CharField(label=TRANS_MSG.get(MsgIndicator.PASSWORD), widget=forms.PasswordInput)


class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'password1', 'password2']
        labels = {
            "first_name": TRANS_MSG[MsgIndicator.FIRST_NAME],
            "last_name": TRANS_MSG[MsgIndicator.LAST_NAME],
            "password1": TRANS_MSG[MsgIndicator.PASSWORD],
            "password2": TRANS_MSG[MsgIndicator.PASSWORD_CONFIRM],
        }

    def clean(self):
        cleaned_data = super().clean()
        first_name = cleaned_data.get("first_name")
        last_name = cleaned_data.get("last_name")

        if first_name and last_name:
            exists = Invitee.objects.filter(
                first_name__iexact=first_name.strip().lower(),
                last_name__iexact=last_name.strip().lower()
            ).exists()

            if not exists:
                raise forms.ValidationError(
                    _("%(fn)s %(ln)s, you are not in the invitation list. If you wish to play please contact the administrator.") % {
                        "fn": first_name.strip().title(),
                        "ln": last_name.strip().title(),
                    }
                )

            username = f"{first_name.strip().lower()}.{last_name.strip().lower()}"

            if User.objects.filter(username=username).exists():
                raise forms.ValidationError(
                    _("A user with this name already exists.")
                )

        return cleaned_data
