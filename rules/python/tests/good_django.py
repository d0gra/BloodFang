from django.contrib.auth.password_validation import validate_password
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.html import format_html


def badge(name):
    return format_html("<b>{}</b>", name)


def report(request, order):
    return Item.objects.raw("SELECT * FROM item WHERE id = %s", [order])


def page(request):
    return render(request, "page.html", {"title": "Hi"})


def data(request):
    return JsonResponse({"ok": True})


def change(user, new):
    validate_password(new, user)
    user.set_password(new)


def update(request):
    form = ProfileForm(request.POST)
    if form.is_valid():
        name = form.cleaned_data["name"]
