from functools import wraps
import jwt
from flask import current_app, g, jsonify, request


def jwt_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"code": "UNAUTHORIZED", "message": "Missing or invalid Authorization header."}), 401

        token = auth_header.removeprefix("Bearer ").strip()
        if not token:
            return jsonify({"code": "UNAUTHORIZED", "message": "Missing token."}), 401

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"code": "TOKEN_EXPIRED", "message": "Token has expired."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"code": "INVALID_TOKEN", "message": "Invalid token."}), 401

        g.current_user_id = int(payload["sub"])
        g.current_user_role = payload.get("role", "user")
        return fn(*args, **kwargs)

    return wrapper
