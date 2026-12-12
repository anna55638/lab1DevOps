import socket

from flask import jsonify, request

from db import connect

POD = socket.gethostname()


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def has_blank_text(data):
    for field in ("name", "title"):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or not value.strip():
                return True
    return False


def install_common(app, service):
    @app.after_request
    def add_pod(resp):
        resp.headers["X-Pod"] = POD
        return resp

    def health():
        return jsonify({
            "status": "ok",
            "service": service,
            "pod": POD
        })

    app.add_url_rule(
        "/health",
        endpoint="health",
        view_func=health
    )

    return health


def register_crud(app, table, fields, validate=None, enrich=None):
    route = f"/api/{table}"
    columns = ",".join(fields)
    marks = ",".join(["%s"] * len(fields))

    def check(data):
        if any(f not in data for f in fields):
            raise ApiError(400, "Missing required field")

        if has_blank_text(data):
            raise ApiError(400, "Text fields must not be empty")

        if validate:
            validate(data)

    def create():
        data = request.get_json(silent=True) or {}
        check(data)

        with connect() as conn:
            row = conn.execute(
                f"INSERT INTO {table} ({columns}) VALUES ({marks}) RETURNING *",
                [data[f] for f in fields]
            ).fetchone()

        return jsonify(row), 201

    def list_items():
        with connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM {table} ORDER BY id"
            ).fetchall()

        if enrich:
            rows = enrich(rows)

        return jsonify(rows)

    def get_item(item_id):
        with connect() as conn:
            row = conn.execute(
                f"SELECT * FROM {table} WHERE id = %s",
                [item_id]
            ).fetchone()

        if row is None:
            raise ApiError(404, "Not found")

        return jsonify(row)

    def update(item_id):
        data = request.get_json(silent=True) or {}
        check(data)

        sets = ",".join(f"{f} = %s" for f in fields)

        with connect() as conn:
            row = conn.execute(
                f"UPDATE {table} SET {sets} WHERE id = %s RETURNING *",
                [data[f] for f in fields] + [item_id]
            ).fetchone()

        if row is None:
            raise ApiError(404, "Not found")

        return jsonify(row)

    def delete(item_id):
        with connect() as conn:
            cur = conn.execute(
                f"DELETE FROM {table} WHERE id = %s",
                [item_id]
            )

        if cur.rowcount == 0:
            raise ApiError(404, "Not found")

        return jsonify({"deleted": item_id})

    app.add_url_rule(
        route, f"{table}_create", create, methods=["POST"]
    )

    app.add_url_rule(
        route, f"{table}_list", list_items, methods=["GET"]
    )

    app.add_url_rule(
        f"{route}/<int:item_id>",
        f"{table}_get", get_item, methods=["GET"]
    )

    app.add_url_rule(
        f"{route}/<int:item_id>",
        f"{table}_update", update, methods=["PUT"]
    )

    app.add_url_rule(
        f"{route}/<int:item_id>",
        f"{table}_delete", delete, methods=["DELETE"]
    )


def install_errors(app):
    @app.errorhandler(ApiError)
    def api_error(e):
        return jsonify({"error": e.message}), e.status