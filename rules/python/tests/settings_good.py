import os

DEBUG = os.environ.get("DEBUG") == "1"
ALLOWED_HOSTS = ["app.example.com"]
SECRET_KEY = os.environ["SECRET_KEY"]
SESSION_COOKIE_SECURE = True
REST_FRAMEWORK = {"DEFAULT_THROTTLE_RATES": {"anon": "100/day"}}
