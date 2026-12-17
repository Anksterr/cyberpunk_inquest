"""Local Inquest UI preview. Run with Python and Django 5.2.

Never import this module into the real project. It serves only loopback,
uses fictional players and accepts demo sign-in without authenticating.
No production settings, database, account records or mail services are used.
"""

import secrets
import os
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from django import forms
from django.conf import settings
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler
from django.core.wsgi import get_wsgi_application
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.views.decorators.debug import sensitive_post_parameters
from django.views.static import serve


ROOT = Path(__file__).resolve().parent
HOST, PORT = "127.0.0.1", int(os.environ.get("INQUEST_PREVIEW_PORT", "4176"))
ZONE = ZoneInfo("Asia/Kolkata")
OPENED = datetime.now(ZONE).replace(microsecond=0)
START = OPENED + timedelta(days=3, hours=9, minutes=41)

settings.configure(
    DEBUG=False,
    SECRET_KEY=secrets.token_urlsafe(64),
    ALLOWED_HOSTS=[HOST, "localhost"],
    ROOT_URLCONF=__name__,
    TIME_ZONE=ZONE.key,
    USE_TZ=True,
    STATIC_URL="/static/",
    # Discard every session on server restart. Store only demo progress.
    SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies",
    SESSION_COOKIE_NAME=f"club_inq_{PORT}",
    SESSION_EXPIRE_AT_BROWSER_CLOSE=True,
    CSRF_COOKIE_NAME=f"club_csrf_{PORT}",
    CSRF_COOKIE_AGE=None,
    EMAIL_BACKEND="django.core.mail.backends.dummy.EmailBackend",
    MIDDLEWARE=[
        "django.contrib.sessions.middleware.SessionMiddleware",
        "django.middleware.common.CommonMiddleware",
        "django.middleware.csrf.CsrfViewMiddleware",
    ],
    TEMPLATES=[{
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [ROOT / "inqapp/templates", ROOT / "templates"],
        "OPTIONS": {
            # Read edits on the next refresh even when debug pages are off.
            "loaders": ["django.template.loaders.filesystem.Loader"],
            "context_processors": [
                "django.template.context_processors.request",
                f"{__name__}.preview_context",
            ],
        },
    }],
)


class Player(SimpleNamespace):
    def get_username(self):
        return self.username

    def __str__(self):
        return self.name


def player(request):
    """The preview identity is independent of all submitted account fields."""
    active = getattr(request, "session", {}).get("entered", False)
    name = "Mira Sen" if active else ""
    email = "mira@example.test" if active else ""
    return Player(
        id=1 if active else None, pk=1 if active else None,
        name=name, username=email, email=email, user_name=email, mobile="",
        first_name="Mira" if active else "", last_name="Sen" if active else "",
        college="NIT Durgapur" if active else "",
        is_authenticated=active, is_anonymous=not active, is_active=active,
        score=request.session.get("solved", 0) if active else 0,
        last_updated=OPENED if active else None,
    )


def preview_context(request):
    request.user = player(request)
    return {"preview": True, "user": request.user}


def home(request):
    now = datetime.now(ZONE)
    phase = request.GET.get("phase", "upcoming")
    if phase == "live":
        return render(request, "welcome.html", {
            "phase": "live", "started": True, "message": "Game is Live!",
            "timeleft": max(1, int((OPENED + timedelta(hours=24) - now).total_seconds())),
        })
    if phase == "ended":
        return render(request, "welcome.html", {
            "phase": "ended", "started": True, "message": "Event ended!",
        })
    return render(request, "timer.html", {
        "phase": "upcoming", "started": False,
        "starttime": START.isoformat(),
        "starttime_display": START.strftime("%Y/%m/%d %H:%M:%S"),
        "timeleft": max(0, int((START - now).total_seconds())),
    })


# A sound, a reflection, then the source of a silver path across water.
# Solutions stay here. Only the visible clue and hint enter the template.
CLUES = (
    (
        "In an empty hall I know every language, yet I can never speak first. "
        "Call out your name and I’ll give it back in your own voice. What am I?",
        "Try shouting across a canyon.",
        {"echo", "anecho", "theecho"},
    ),
    (
        "A note on the glass reads NJSSPS. Beneath it, the maker has written, "
        "“I moved every letter one step ahead.” What object bears the note?",
        "Reverse the shift. N becomes M, and J becomes I.",
        {"mirror", "amirror", "themirror"},
    ),
    (
        "My face changes, but my shape stays round. Over the sea I lay a silver path. "
        "Only borrowed light lets you see me. Night after night I circle the Earth.",
        "Read the first letter of each of the four sentences.",
        {"moon", "themoon"},
    ),
)


class AnswerForm(forms.Form):
    answer = forms.CharField(max_length=50)


def enter(request, restart=False):
    request.session["entered"] = True
    if restart:
        request.session.pop("solved", None)
        request.session.pop("flash", None)
    return redirect("inquest")


def question(request):
    if not request.session.get("entered"):
        request.session["entered"] = True
    total = len(CLUES)
    solved = request.session.get("solved", 0)
    if request.method == "POST" and solved < total:
        answer = "".join(request.POST.get("answer", "").casefold().split())
        correct = answer in CLUES[solved][2]
        if correct:
            request.session["solved"] = solved + 1
        request.session["flash"] = "Correct Answer" if correct else "Try Harder"
        return redirect("inquest")

    completed = solved == total
    text, hint = ("", "") if completed else CLUES[solved][:2]
    return render(request, "question.html", {
        "question": SimpleNamespace(
            question=text, message=hint, image=None, audio_question=None,
        ),
        "form": AnswerForm(), "flash": request.session.pop("flash", ""),
        "completed": completed, "level": min(solved + 1, total),
        "n": solved, "total": total,
    })


NAMES = (
    "Nila Roy", "Kabir Das", "Aria Bose", "Ishaan Jain", "Zoya Shah",
    "Ritwik Paul", "Meera Rao", "Pranav Iyer", "Ayaan Dey", "Ira Kapur",
    "Devi Menon", "Samir Ali", "Ojas Mehta", "Amrita Kar", "Lila Bose",
    "Aditya Pillai", "Mahira Khan", "Rohit Nair", "Nisha Bhat", "Pari Saha",
    "Vikram Nath", "Rayan Suri", "Tara Ray", "Neil Rao", "Anika Pal",
    "Varun Kumar", "Kavya Mitra", "Rishabh Sen", "Dhruv Sinha", "Tia Gill",
)
COLLEGES = (
    "NIT Durgapur", "Jadavpur University", "IIT Kharagpur", "NIT Rourkela",
    "IIEST Shibpur", "University of Calcutta", "IIT Guwahati",
)


def leaderboard(request):
    entries = [
        Player(
            name=name, pk=i + 2, id=i + 2, college=COLLEGES[i % len(COLLEGES)],
            score=max(0, 3 - (i + 4) // 9),
            last_updated=OPENED - timedelta(minutes=len(NAMES) - i),
        )
        for i, name in enumerate(NAMES)
    ]
    current = player(request)
    if current.is_authenticated:
        entries.append(current)
    entries.sort(key=lambda row: (-row.score, row.last_updated))
    pages = Paginator(entries, 20)
    try:
        participants = pages.page(request.GET.get("page", 1))
    except (PageNotAnInteger, EmptyPage):
        participants = pages.page(1)
    return render(request, "leaderboard.html", {
        "participants": participants, "lists": participants.start_index() - 1,
    })


class LoginForm(forms.Form):
    username = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput)


class SignUpForm(forms.Form):
    name = forms.CharField()
    mobile = forms.CharField()
    username = forms.EmailField(label="Email")
    college = forms.CharField()
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)


class ResetForm(forms.Form):
    email = forms.EmailField()


class NewPasswordForm(forms.Form):
    new_password1 = forms.CharField(label="New password", widget=forms.PasswordInput)
    new_password2 = forms.CharField(label="Confirm new password", widget=forms.PasswordInput)


class ChangeForm(NewPasswordForm):
    old_password = forms.CharField(label="Current password", widget=forms.PasswordInput)
    field_order = ("old_password", "new_password1", "new_password2")


@sensitive_post_parameters()
def sign_in(request, signup=False):
    if request.method == "POST":
        # Do not authenticate, copy, log or retain any submitted credentials.
        request.session["entered"] = True
        return redirect("/?phase=live")
    template = "signup.html" if signup else "registration/login.html"
    return render(request, template, {"form": SignUpForm() if signup else LoginForm()})


def sign_out(request):
    request.session.flush()
    return render(request, "registration/logged_out.html")


@sensitive_post_parameters()
def reset(request):
    if request.method == "POST":
        return redirect("password_reset_done")
    return render(request, "registration/password_reset_form.html", {"form": ResetForm()})


def reset_done(request, email=False):
    demo = {"uid": "demo", "token": "preview"}
    link = reverse("password_reset_confirm", kwargs={
        "uidb64": demo["uid"], "token": demo["token"],
    })
    if email:
        if not (ROOT / "templates/registration/password_reset_email.html").exists():
            return HttpResponse(
                "Inquest demo password reset\n\nOpen this link to try the reset form.\n"
                + request.build_absolute_uri(link)
                + "\n\nThis message was generated locally. No email was sent.",
                content_type="text/plain; charset=utf-8",
            )
        return render(request, "registration/password_reset_email.html", {
            **demo, "protocol": "http", "domain": request.get_host(),
            "site_name": "Inquest", "email": "mira@example.test",
            "user": Player(username="mira@example.test", name="Mira Sen"),
        }, content_type="text/plain; charset=utf-8")
    return render(request, "registration/password_reset_done.html", {
        "preview_reset_url": link,
        "preview_email_url": "/preview/reset-email/",
    })


@sensitive_post_parameters()
def new_password(request, uidb64=None, token=None):
    change = uidb64 is None
    valid = change or (uidb64, token) == ("demo", "preview")
    template = "password_change_form" if change else "password_reset_confirm"
    form = ChangeForm() if change else NewPasswordForm()
    message = ""
    if valid and request.method == "POST":
        if not request.POST.get("new_password1"):
            message = "Enter a sample password."
        elif request.POST.get("new_password1") == request.POST.get("new_password2"):
            return redirect("password_change_done" if change else "password_reset_complete")
        else:
            message = "The passwords do not match."
    return render(request, f"registration/{template}.html", {
        "form": form, "validlink": valid, "message": message,
    })


def page(request, template):
    return render(request, template)


def missing(request, exception=None):
    return render(request, "404.html", status=404)


def error(request):
    return render(request, "500.html", status=500)


handler404, handler500 = missing, error
urlpatterns = [
    path("", home, name="home"),
    path("inquest/", question, name="inquest"),
    path("leaderboard/", leaderboard, name="leaderboard"),
    path("contact-us/", page, {"template": "contact.html"}, name="contact"),
    path("profile/", page, {"template": "profile.html"}, name="profile"),
    path("accounts/profile/", page, {"template": "temp.html"}, name="profile"),
    path("signin/", sign_in, name="signin"),
    path("signup/", sign_in, {"signup": True}, name="signup"),
    path("login/", sign_in, name="login"),
    path("logout/", sign_out, name="logout"),
    path("inquest/login/", sign_in, name="login"),
    path("inquest/logout/", sign_out, name="logout"),
    path("inquest/password_change/", new_password, name="password_change"),
    path("inquest/password_change/done/", page,
         {"template": "registration/password_change_done.html"}, name="password_change_done"),
    path("inquest/password_reset/", reset, name="password_reset"),
    path("inquest/password_reset/done/", reset_done, name="password_reset_done"),
    path("inquest/reset/<uidb64>/<token>/", new_password, name="password_reset_confirm"),
    path("inquest/reset/done/", page,
         {"template": "registration/password_reset_complete.html"}, name="password_reset_complete"),
    path("nopage/", missing, name="404"),
    path("preview/500/", error, name="500"),
    path("preview/enter/", enter, name="preview_enter"),
    path("preview/restart/", enter, {"restart": True}, name="preview_restart"),
    path("preview/reset-email/", reset_done, {"email": True}, name="preview_email"),
    path("static/<path:path>", serve, {"document_root": ROOT / "inqapp/static"}),
]


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        # Local demo forms never need an access log.
        pass


application = get_wsgi_application()

if __name__ == "__main__":
    with ThreadedWSGIServer((HOST, PORT), QuietHandler) as server:
        server.set_app(application)
        print(f"Inquest preview  http://{HOST}:{PORT}/", flush=True)
        print("Local demo only. Use fictional details on all forms.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
