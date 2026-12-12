from flask import Flask

from crud import POD, install_common, install_errors, register_crud
from db import init

SERVICE = "catalog-service"

SCHEMA = """
CREATE TABLE IF NOT EXISTS styles (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS studios (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);
"""

app = Flask(__name__)

health = install_common(app, SERVICE)

app.add_url_rule(
    "/api/catalog/health",
    endpoint="catalog_health",
    view_func=health
)

install_errors(app)

register_crud(app, "styles", ["name"])
register_crud(app, "studios", ["name"])

init(SCHEMA)

print(f"{SERVICE} started, pod {POD}", flush=True)