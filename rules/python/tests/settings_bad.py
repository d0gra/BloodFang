# expect: py.django.settings-insecure
DEBUG = True
# expect: py.django.settings-insecure
ALLOWED_HOSTS = ["*"]
# expect: py.django.settings-insecure
SESSION_COOKIE_SECURE = False
# expect: py.django.rest-no-throttle
REST_FRAMEWORK = {"DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"]}
