from flask import Flask, jsonify

from crud import POD, install_common, install_errors, register_crud
from db import init

SERVICE = "instructors-service"

SCHEMA = """
CREATE TABLE IF NOT EXISTS instructors (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);
"""

app = Flask(__name__)

health = install_common(app, SERVICE)

app.add_url_rule(
    "/api/instructors/health",
    endpoint="instructors_health",
    view_func=health
)

install_errors(app)

register_crud(app, "instructors", ["name"])

init(SCHEMA)

print(f"{SERVICE} started, pod {POD}", flush=True)