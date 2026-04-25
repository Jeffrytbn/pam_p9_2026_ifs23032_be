from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from app.models.user_model import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    POST /auth/login
    Body  : { "username": "admin", "password": "admin123" }
    -------------------------------------------------------
    200 → { "message": "Login success", "token": "...", "user": {...} }
    401 → { "message": "Invalid credentials" }
    """
    data = request.get_json()

    if not data:
        return jsonify({"message": "Request body is required"}), 400

    username = str(data.get("username", "")).strip()
    password = str(data.get("password", "")).strip()

    if not username or not password:
        return jsonify({"message": "Username and password are required"}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({"message": "Invalid credentials"}), 401

    token = create_access_token(identity=user.id)

    return jsonify({
        "message": "Login success",
        "token":   token,
        "user":    user.to_dict(),
    }), 200
