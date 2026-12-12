import os
import urllib.request
import urllib.error

from flask import Flask

from crud import POD, ApiError, install_common, install_errors, register_crud
from db import init

SERVICE = "classes-service"

INSTRUCTORS_URL = os.environ.get(
    "INSTRUCTORS_URL", "http://instructors-service:5000"
)

CATALOG_URL = os.environ.get(
    "CATALOG_URL", "http://catalog-service:5000"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS classes (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    instructor_id INTEGER NOT NULL,
    style_id INTEGER,
    studio_id INTEGER,
    duration INTEGER
);
"""


def exists_in(url):
    try:
        with urllib.request.urlopen(url, timeout=3):
            return True
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return False
        raise ApiError(503, "Dependent service error")
    except Exception:
        raise ApiError(503, "Dependent service unavailable")


def validate(data):
    checks = [
        (
            f"{INSTRUCTORS_URL}/api/instructors/{data['instructor_id']}",
            "Instructor not found"
        ),
        (
            f"{CATALOG_URL}/api/styles/{data['style_id']}",
            "Dance style not found"
        ),
        (
            f"{CATALOG_URL}/api/studios/{data['studio_id']}",
            "Studio not found"
        )
    ]

    for url, message in checks:
        if not exists_in(url):
            raise ApiError(400, message)


app = Flask(__name__)

health = install_common(app, SERVICE)

app.add_url_rule(
    "/api/classes/health",
    endpoint="classes_health",
    view_func=health
)

install_errors(app)

register_crud(
    app,
    "classes",
    ["title", "instructor_id", "style_id", "studio_id", "duration"],
    validate=validate
)

init(SCHEMA)

print(f"{SERVICE} started, pod {POD}", flush=True)