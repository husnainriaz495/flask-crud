import uuid
from datetime import datetime, timedelta
from functools import wraps

import jwt
from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash

import data

auth_bp = Blueprint("auth", __name__)


def make_token(user_id):
    payload = {
        "user_id": user_id,
        "jti": str(uuid.uuid4()),
        "iat": datetime.utcnow(), 
        "exp": datetime.utcnow() + timedelta(hours=current_app.config["JWT_EXPIRY_HOURS"]),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")

        if not header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = header.split(" ")[1]

        try:
            payload = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        if data.token_is_revoked(payload["jti"]):
            return jsonify({"error": "Token has been revoked, please log in again"}), 401

        request.user_id = payload["user_id"]
        request.jti = payload["jti"]

        return route_function(*args, **kwargs)
    return wrapper


@auth_bp.route("/register", methods=["POST"])
def register():
    body = request.get_json() or {}
    username = body.get("username", "").strip()
    password = body.get("password", "")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    if data.find_user(username):
        return jsonify({"error": "username already taken"}), 409

    data.create_user(username, generate_password_hash(password))

    current_app.logger.info(f"new user registered: {username}")
    return jsonify({"message": "registered successfully"}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    body = request.get_json() or {}
    username = body.get("username", "")
    password = body.get("password", "")

    user = data.find_user(username)

   
    if not user or not check_password_hash(user["password_hash"], password):
        current_app.logger.warning(f"failed login attempt: {username}")
        return jsonify({"error": "invalid username or password"}), 401

    token = make_token(user["id"])
    current_app.logger.info(f"user logged in: {username}")
    return jsonify({"token": token, "username": user["username"]}), 200


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    data.revoke_token(request.jti)
    current_app.logger.info(f"user id {request.user_id} logged out")
    return jsonify({"message": "logged out successfully"}), 200