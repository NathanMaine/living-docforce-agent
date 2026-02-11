"""Sample notifications service code with API endpoints."""

from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/v2/notify", methods=["POST"])
def create_notification():
    """Create a new notification."""
    data = request.get_json()
    channel = data.get("channel", "email")
    return jsonify({"status": "queued", "channel": channel}), 201


@app.route("/v2/notify/<notification_id>", methods=["GET"])
def get_notification(notification_id):
    """Get notification status."""
    return jsonify({"id": notification_id, "status": "delivered"})


@app.route("/v2/notify/<notification_id>", methods=["DELETE"])
def delete_notification(notification_id):
    """Delete a notification."""
    return jsonify({"deleted": True})


@app.route("/v2/channels", methods=["GET"])
def list_channels():
    """List supported notification channels."""
    return jsonify({"channels": ["email", "sms", "push"]})
