from django.contrib.auth.backends import ModelBackend


class AllowInactiveModelBackend(ModelBackend):
    """
    Lets authenticate() succeed even for inactive (unverified) users, so that
    AuthenticationForm.confirm_login_allowed() can raise its specific
    "This account is inactive." message instead of a generic invalid-login
    error. The account still can't actually log in until it's active -
    confirm_login_allowed() blocks it either way.
    """

    def user_can_authenticate(self, user):
        return True
