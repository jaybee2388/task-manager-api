from flask import Blueprint, g, jsonify, request
from ..auth.decorators import jwt_required
from ..extensions import db
from ..models import Task

tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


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

    return jsonify({
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "user_id": task.user_id,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat(),
    }), 201


@tasks_bp.route("", methods=["GET"])
@jwt_required
def list_tasks():
    tasks = Task.query.filter_by(user_id=g.current_user_id).order_by(Task.id.asc()).all()

    return jsonify([
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "user_id": task.user_id,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat(),
        }
        for task in tasks
    ]), 200


@tasks_bp.route("/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        return jsonify({"code": "NOT_FOUND", "message": "Task not found."}), 404

    return jsonify({
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "user_id": task.user_id,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat(),
    }), 200
