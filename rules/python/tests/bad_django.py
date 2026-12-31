from django.db.models import Func
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.views.decorators.csrf import csrf_exempt


def bio(request, user):
    # expect: py.django.mark-safe
    return mark_safe(user.bio)


def badge(name):
    # expect: py.django.format-html-prebuilt
    return format_html(f"<b>{name}</b>")


# expect: py.django.csrf-exempt
@csrf_exempt
def webhook(request):
    pass


def report(request, order):
    # expect: py.django.raw-sql
    return Item.objects.raw("SELECT * FROM item ORDER BY " + order)


# expect: py.django.raw-sql
class Lower(Func):
    function = "LOWER"


def page(request):
    # expect: py.django.autoescape-off
    opts = {"autoescape": False}
    # expect: py.django.direct-httpresponse
    return HttpResponse(body)


def home(request):
    secret = settings.SECRET_KEY
    # expect: py.django.template-context-globals
    return render(request, "home.html", locals())


def reset(user):
    # expect: py.django.empty-password
    user.set_password("")
    user.save()


def change(user, new):
    # expect: py.django.unvalidated-password
    user.set_password(new)
    user.save()


def update(request):
    form = ProfileForm(request.POST)
    if form.is_valid():
        # expect: py.django.post-after-validation
        name = request.POST["name"]
