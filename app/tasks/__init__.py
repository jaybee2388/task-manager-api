from datetime import datetime, timezone
import math
from flask import Blueprint, g, jsonify, request
from ..auth.decorators import jwt_required
from ..extensions import db
from ..models import Task

tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _serialize_task(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "user_id": task.user_id,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat(),
    }


@tasks_bp.route("", methods=["POST"])
@jwt_required
def create_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"code": "VALIDATION_ERROR", "message": "Title is required."}), 400

    title = title.strip()
    if len(title) > 200:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Title must be 200 characters or fewer."}), 400

    description = data.get("description")
    if description is not None and not isinstance(description, str):
        return jsonify({"code": "VALIDATION_ERROR", "message": "Description must be a string."}), 400

    status = data.get("status", "todo")
    allowed_statuses = {"todo", "in_progress", "done"}
    if not isinstance(status, str) or status not in allowed_statuses:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Status must be one of: todo, in_progress, done."}), 400

    task = Task(
        title=title,
        description=description.strip() if isinstance(description, str) else None,
        status=status,
        user_id=g.current_user_id,
    )
    db.session.add(task)
    db.session.commit()

    return jsonify(_serialize_task(task)), 201


@tasks_bp.route("", methods=["GET"])
@jwt_required
def list_tasks():
    raw_page = request.args.get("page")
    raw_per_page = request.args.get("per_page")

    if raw_page is None:
        page = 1
    else:
        try:
            page = int(raw_page)
        except ValueError:
            return jsonify({"code": "VALIDATION_ERROR", "message": "page must be an integer."}), 400
        if page <= 0:
            return jsonify({"code": "VALIDATION_ERROR", "message": "page must be greater than 0."}), 400

    if raw_per_page is None:
        per_page = 10
    else:
        try:
            per_page = int(raw_per_page)
        except ValueError:
            return jsonify({"code": "VALIDATION_ERROR", "message": "per_page must be an integer."}), 400
        if per_page <= 0 or per_page > 50:
            return jsonify({"code": "VALIDATION_ERROR", "message": "per_page must be between 1 and 50."}), 400

    base_query = Task.query.filter_by(user_id=g.current_user_id).order_by(Task.id.asc())
    total = base_query.count()
    pages = math.ceil(total / per_page) if total > 0 else 0
    tasks = base_query.limit(per_page).offset((page - 1) * per_page).all()

    return jsonify({
        "items": [_serialize_task(task) for task in tasks],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200


@tasks_bp.route("/<int:task_id>", methods=["GET"])
@jwt_required
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task or task.user_id != g.current_user_id:
        return jsonify({"code": "NOT_FOUND", "message": "Task not found."}), 404

    return jsonify(_serialize_task(task)), 200


@tasks_bp.route("/<int:task_id>", methods=["PATCH"])
@jwt_required
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if not task or task.user_id != g.current_user_id:
        return jsonify({"code": "NOT_FOUND", "message": "Task not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Request body must be a non-empty JSON object."}), 400

    allowed_fields = {"title", "description", "status"}
    disallowed = set(data.keys()) - allowed_fields
    if disallowed:
        return jsonify({"code": "VALIDATION_ERROR", "message": f"Disallowed field(s): {', '.join(sorted(disallowed))}."}), 400

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title.strip():
            return jsonify({"code": "VALIDATION_ERROR", "message": "Title must be a non-empty string."}), 400
        title = title.strip()
        if len(title) > 200:
            return jsonify({"code": "VALIDATION_ERROR", "message": "Title must be 200 characters or fewer."}), 400
        task.title = title

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return jsonify({"code": "VALIDATION_ERROR", "message": "Description must be a string or null."}), 400
        task.description = description.strip() if isinstance(description, str) else None

    if "status" in data:
        status = data["status"]
        allowed_statuses = {"todo", "in_progress", "done"}
        if not isinstance(status, str) or status not in allowed_statuses:
            return jsonify({"code": "VALIDATION_ERROR", "message": "Status must be one of: todo, in_progress, done."}), 400
        task.status = status

    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify(_serialize_task(task)), 200


@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@jwt_required
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if not task or task.user_id != g.current_user_id:
        return jsonify({"code": "NOT_FOUND", "message": "Task not found."}), 404

    db.session.delete(task)
    db.session.commit()
    return "", 204
