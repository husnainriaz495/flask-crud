from flask import Blueprint, request, jsonify, current_app
import data
from auth import login_required
from archive import archive_old_items

items_bp = Blueprint("items", __name__)


@items_bp.route("/items", methods=["GET"])
@login_required
def list_items():
    my_items = data.get_items_owned_by(request.user_id)
    my_items.sort(key=lambda item: item["created_at"], reverse=True)  # newest first
    return jsonify(my_items), 200


@items_bp.route("/items/<int:item_id>", methods=["GET"])
@login_required
def get_single_item(item_id):
    item = data.find_item(item_id, request.user_id)
    if not item:
        return jsonify({"error": "item not found"}), 404
    return jsonify(item), 200


@items_bp.route("/items", methods=["POST"])
@login_required
def add_item():
    body = request.get_json() or {}
    name = body.get("name", "").strip()
    age = body.get("age")

    if not name or age is None:
        return jsonify({"error": "name and age are required"}), 400

    new_item = data.create_item(request.user_id, name, age)
    current_app.logger.info(f"item {new_item['id']} created by user {request.user_id}")
    return jsonify(new_item), 201


@items_bp.route("/items/<int:item_id>", methods=["PUT"])
@login_required
def edit_item(item_id):
    body = request.get_json() or {}
    name = body.get("name", "").strip()
    age = body.get("age")

    if not name or age is None:
        return jsonify({"error": "name and age are required for a full update"}), 400

    updated = data.update_item(item_id, request.user_id, name, age)
    if not updated:
        return jsonify({"error": "item not found"}), 404

    current_app.logger.info(f"item {item_id} updated by user {request.user_id}")
    return jsonify(updated), 200




@items_bp.route("/items/<int:item_id>", methods=["PATCH"])
@login_required
def patch_item_route(item_id):
    body = request.get_json() or {}

    if "name" not in body and "age" not in body:
        return jsonify({"error": "send at least one of: name, age"}), 400

    updated = data.patch_item(item_id, request.user_id, body)
    if not updated:
        return jsonify({"error": "item not found"}), 404

    current_app.logger.info(f"item {item_id} patched by user {request.user_id}")
    return jsonify(updated), 200

@items_bp.route("/items/<int:item_id>", methods=["DELETE"])
@login_required
def remove_item(item_id):
    was_deleted = data.delete_item(item_id, request.user_id)
    if not was_deleted:
        return jsonify({"error": "item not found"}), 404

    current_app.logger.info(f"item {item_id} deleted by user {request.user_id}")
    return jsonify({"message": "item deleted"}), 200


@items_bp.route("/admin/archive", methods=["POST"])
@login_required
def trigger_archive():
   
    zip_path = archive_old_items(current_app._get_current_object())
    if zip_path:
        return jsonify({"message": "archive created", "file": zip_path}), 200
    return jsonify({"message": "nothing to archive"}), 200