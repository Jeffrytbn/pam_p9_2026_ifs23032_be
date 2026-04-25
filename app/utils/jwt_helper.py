from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models.user_model import User


def token_required(fn):
    """
    Decorator proteksi endpoint dengan JWT.
    Setiap endpoint yang di-decorate wajib menyertakan header:
        Authorization: Bearer <token>

    Inject current_user sebagai argumen pertama fungsi yang di-decorate.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id      = get_jwt_identity()
            current_user = User.query.get(user_id)

            if not current_user:
                return jsonify({"message": "User not found"}), 401

            return fn(current_user, *args, **kwargs)

        except Exception as e:
            return jsonify({"message": "Token invalid or expired", "error": str(e)}), 401

    return wrapper
