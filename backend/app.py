from flask import Flask, jsonify, request
from flask_cors import CORS

import database

app = Flask(__name__)
CORS(app)  # Allows the JavaScript frontend to call this API.

# Create the database table when the server starts.
database.init_db()

MAX_NAME_LENGTH = 200


# ---------- Helper ----------
def error_response(message, status_code):
    """Return errors in one consistent JSON format."""
    return jsonify({"error": message}), status_code


# ---------- Routes ----------
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    tasks = database.get_all_tasks()
    return jsonify(tasks), 200


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response("Request body must be valid JSON.", 400)

    name = data.get("name")

    if not isinstance(name, str) or not name.strip():
        return error_response("'name' is required and must be a non-empty string.", 400)

    name = name.strip()
    if len(name) > MAX_NAME_LENGTH:
        return error_response(
            f"'name' must be {MAX_NAME_LENGTH} characters or fewer.", 400
        )

    task = database.add_task(name)
    return jsonify(task), 201


@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def update_task(task_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response("Request body must be valid JSON.", 400)

    completed = data.get("completed")

    if not isinstance(completed, bool):
        return error_response("'completed' is required and must be true or false.", 400)

    task = database.update_task_status(task_id, completed)

    if task is None:
        return error_response(f"Task with id {task_id} not found.", 404)

    return jsonify(task), 200


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def remove_task(task_id):
    deleted = database.delete_task(task_id)

    if not deleted:
        return error_response(f"Task with id {task_id} not found.", 404)

    return jsonify({"message": f"Task {task_id} deleted."}), 200


# ---------- Error handlers (always return JSON, never HTML) ----------
@app.errorhandler(404)
def not_found(e):
    return error_response("Resource not found.", 404)


@app.errorhandler(405)
def method_not_allowed(e):
    return error_response("Method not allowed.", 405)


@app.errorhandler(500)
def server_error(e):
    return error_response("Something went wrong on the server.", 500)


if __name__ == "__main__":
    app.run(debug=True, port=5000)