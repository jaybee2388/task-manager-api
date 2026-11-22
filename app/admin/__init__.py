from flask import Blueprint, g, jsonify
from ..auth.decorators import jwt_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/ping")
@jwt_required
def admin_ping():
    if g.current_user_role != "admin":
        return jsonify({"code": "FORBIDDEN", "message": "Admin access required."}), 403

    return jsonify({"status": "ok", "role": g.current_user_role}), 200
