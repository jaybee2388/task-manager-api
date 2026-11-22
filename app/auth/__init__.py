from datetime import datetime, timedelta, timezone
import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from ..extensions import db
from ..models import User
from .decorators import jwt_required

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return jsonify({"code": "VALIDATION_ERROR", "message": "Email is required."}), 400

    email = email.strip().lower()
    if len(email) > 255 or "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Email must be a valid email address."}), 400

    if not isinstance(password, str) or not password.strip():
        return jsonify({"code": "VALIDATION_ERROR", "message": "Password is required."}), 400

    if len(password) < 8 or len(password) > 128:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Password must be between 8 and 128 characters."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"code": "DUPLICATE_EMAIL", "message": "Email already registered."}), 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return jsonify({"code": "VALIDATION_ERROR", "message": "Email is required."}), 400

    email = email.strip().lower()
    if len(email) > 255 or "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Email must be a valid email address."}), 400

    if not isinstance(password, str) or not password.strip():
        return jsonify({"code": "VALIDATION_ERROR", "message": "Password is required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"code": "INVALID_CREDENTIALS", "message": "Invalid email or password."}), 401

    secret = current_app.config["JWT_SECRET"]
    lifetime = current_app.config["JWT_EXPIRES_SECONDS"]

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(seconds=lifetime),
    }

    token = jwt.encode(payload, secret, algorithm="HS256")
    return jsonify({"access_token": token}), 200


@auth_bp.get("/me")
@jwt_required
def me():
    user = db.session.get(User, g.current_user_id)
    if not user:
        return jsonify({"code": "UNAUTHORIZED", "message": "User not found."}), 401

    return jsonify({
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "created_at": user.created_at.isoformat(),
    }), 200


@auth_bp.get("/profile")
@jwt_required
def get_profile():
    user = db.session.get(User, g.current_user_id)
    if not user:
        return jsonify({"code": "NOT_FOUND", "message": "User not found."}), 404

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }), 200


@auth_bp.patch("/profile")
@jwt_required
def update_profile():
    user = db.session.get(User, g.current_user_id)
    if not user:
        return jsonify({"code": "NOT_FOUND", "message": "User not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"code": "VALIDATION_ERROR", "message": "Request body must be a non-empty JSON object."}), 400

    allowed_fields = {"email"}
    disallowed = set(data.keys()) - allowed_fields
    if disallowed:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": f"Cannot update protected or unknown fields: {', '.join(sorted(disallowed))}.",
        }), 400

    if "email" in data:
        email = data.get("email")
        if not isinstance(email, str) or not email.strip():
            return jsonify({"code": "VALIDATION_ERROR", "message": "Email must be a non-empty string."}), 400

        email = email.strip().lower()
        if len(email) > 255 or "@" not in email or "." not in email.split("@")[-1]:
            return jsonify({"code": "VALIDATION_ERROR", "message": "Email must be a valid email address."}), 400

        existing = User.query.filter(User.email == email, User.id != user.id).first()
        if existing:
            return jsonify({"code": "DUPLICATE_EMAIL", "message": "Email already registered."}), 409

        user.email = email

    db.session.commit()

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }), 200
