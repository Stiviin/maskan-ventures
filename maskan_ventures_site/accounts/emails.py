from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def send_verification_email(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    verify_path = reverse("accounts:verify_email", kwargs={"uidb64": uid, "token": token})
    verify_url = request.build_absolute_uri(verify_path)

    subject = "Verify your Maskan Ventures account"
    message = render_to_string("accounts/email/verify_email.txt", {
        "user": user,
        "verify_url": verify_url,
    })
    send_mail(subject, message, None, [user.email], fail_silently=False)
