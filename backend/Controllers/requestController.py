import json
import smtplib
import threading
from typing import Callable

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import decode_token, get_jwt
from flask_jwt_extended.exceptions import JWTExtendedException
from flask_sock import Sock
from redis import Redis
from simple_websocket import ConnectionClosed

from Help.roles import role_required
from Help.emailManager import EmailManager
from Models.userModel import User, UserRole
from Repositories.adminRepo import AdminRepository

admin_clients = set()
user_clients: dict[str, set] = {}
clients_lock = threading.Lock()

REQUEST_TTL = 3600
PREFIX = "requests:"


def create_request_blueprint(
    red: Redis,
    sock: Sock,
    get_admin_repository: Callable[[], AdminRepository],
) -> Blueprint:
    bp = Blueprint("request", __name__, url_prefix="/api/request")

    admin_only = role_required(red, UserRole.admin)
    reader_only = role_required(red, UserRole.reader)


    def list_requests():
        emails = [
            k[len(PREFIX):]
            for k in red.scan_iter(f"{PREFIX}*")
        ]

        return emails

    def serialize_user(user: User) -> dict[str, int | str]:
        return {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": user.role.value,
        }


    def broadcast(payload: dict):
        message = json.dumps(payload)
        with clients_lock:
            clients = list(admin_clients)
        for ws in clients:
            try:
                ws.send(message)
            except ConnectionClosed:
                with clients_lock:
                    admin_clients.discard(ws)

    def notify_user_sessions(email: str, payload: dict):
        message = json.dumps(payload)
        with clients_lock:
            clients = list(user_clients.get(email, set()))
        for ws in clients:
            try:
                ws.send(message)
            except ConnectionClosed:
                with clients_lock:
                    user_clients.get(email, set()).discard(ws)

    @sock.route("/ws/requests")
    def requests_socket(ws):
        try:
            token = ws.receive(timeout=10)
        except (ConnectionClosed, TimeoutError):
            ws.close(reason=1008, message="Unauthorized")
            return

        if not isinstance(token, str):
            ws.close(reason=1008, message="Unauthorized")
            return

        try:
            claims = decode_token(token)
        except JWTExtendedException:
            ws.close(reason=1008, message="Unauthorized")
            return

        session_key = f"session:{claims['jti']}"
        if red.hget(session_key, "role") != UserRole.admin.value:
            ws.close(reason=1008, message="Forbidden")
            return

        with clients_lock:
            admin_clients.add(ws)

        try:
            while True:
                try:
                    ws.receive(timeout=5)
                except TimeoutError:
                    pass
                if red.hget(session_key, "role") != UserRole.admin.value:
                    ws.close(reason=1008, message="Session expired")
                    break
        except ConnectionClosed:
            return
        finally:
            with clients_lock:
                admin_clients.discard(ws)

    @sock.route("/ws/session")
    def user_session_socket(ws):
        try:
            token = ws.receive(timeout=10)
        except (ConnectionClosed, TimeoutError):
            ws.close(reason=1008, message="Unauthorized")
            return

        if not isinstance(token, str):
            ws.close(reason=1008, message="Unauthorized")
            return

        try:
            claims = decode_token(token)
        except JWTExtendedException:
            ws.close(reason=1008, message="Unauthorized")
            return

        session_key = f"session:{claims['jti']}"
        session = red.hgetall(session_key)
        email = session.get("email")
        if not email or not session.get("role"):
            ws.close(reason=1008, message="Session expired")
            return
        email = email.lower()

        with clients_lock:
            user_clients.setdefault(email, set()).add(ws)

        try:
            while True:
                try:
                    ws.receive(timeout=5)
                except TimeoutError:
                    pass
                if not red.exists(session_key):
                    ws.close(reason=1008, message="Session expired")
                    break
        except ConnectionClosed:
            return
        finally:
            with clients_lock:
                clients = user_clients.get(email)
                if clients:
                    clients.discard(ws)
                    if not clients:
                        user_clients.pop(email, None)



    @bp.get("")
    @admin_only
    def get_requests():
        pending_emails = set(list_requests())
        users = get_admin_repository().list_users()
        return jsonify(
            [
                serialize_user(user)
                for user in users
                if user.email in pending_emails
            ]
        ), 200

    @bp.post("")
    @reader_only
    def promote_request():
        jti = get_jwt()["jti"]
        user = red.hgetall(f"session:{jti}")

        if not user:
            return jsonify({"error": "Sesija ne postoji"}), 401

        email = user["email"]
        requesting_user = get_admin_repository().get_user_by_email(email)
        if requesting_user is None:
            return jsonify(message="The requesting user no longer exists."), 404

        request_key = f"{PREFIX}{email}"
        created = red.set(
            request_key,
            f"session:{jti}",
            nx=True,
            ex=REQUEST_TTL,
        )
        if not created:
            return jsonify({"message": "A role request has already been submitted."}), 409

        broadcast(
            {
                "type": "new_request",
                "email": email,
                "user": serialize_user(requesting_user),
            }
        )

        return jsonify({"message": "Role request submitted."}), 201

    @bp.post("/decision")
    @admin_only
    def decide_request():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON."), 400

        email = body.get("email")
        decision = body.get("decision")
        if not isinstance(email, str) or not email.strip():
            return jsonify(message="A valid email is required."), 400
        email = email.strip().lower()
        if decision not in ("approved", "rejected"):
            return jsonify(message="Decision must be approved or rejected."), 400

        reason = body.get("reason")
        if decision == "rejected":
            if not isinstance(reason, str) or not reason.strip():
                return jsonify(message="A reason is required when rejecting a request."), 400
            reason = reason.strip()
            if len(reason) > 1000:
                return jsonify(message="The rejection reason cannot exceed 1000 characters."), 400
        else:
            reason = None

        request_key = f"{PREFIX}{email}"
        requester_session_key = red.get(request_key)
        if requester_session_key is None:
            return jsonify(message="Role request not found or already processed."), 404

        if isinstance(requester_session_key, bytes):
            requester_session_key = requester_session_key.decode()
        if requester_session_key.startswith("session:"):
            session_email = red.hget(requester_session_key, "email")
            if session_email and session_email.lower() != email:
                return jsonify(message="The request does not match its user session."), 409

        admin_repository = get_admin_repository()
        user = admin_repository.get_user_by_email(email)
        if user is None:
            red.delete(request_key)
            broadcast({"type": "request_decided", "email": email})
            return jsonify(message="The requesting user no longer exists."), 404

        if decision == "approved":
            try:
                user = admin_repository.promote_user_to_author(email)
            except ValueError as error:
                return jsonify(message=str(error)), 409
            if user is None:
                return jsonify(message="The requesting user no longer exists."), 404

            notify_user_sessions(
                email,
                {
                    "type": "session_revoked",
                    "message": (
                        "Your role has changed. Please sign in again to see "
                        "content available for your new role."
                    ),
                },
            )
            for key in red.scan_iter(match="session:*"):
                session_email = red.hget(key, "email")
                if session_email and session_email.lower() == email:
                    red.delete(key)
        elif user.role != UserRole.reader:
            return jsonify(
                message="Only reader accounts can have a role request rejected."
            ), 409

        if decision == "approved":
            subject = "Your author role request was approved"
            message = (
                f"Hello {user.first_name},\n\n"
                "Your request to become an author has been approved. "
                "All of your existing sessions have been signed out. "
                "Please log in again to see content and features available "
                "for your new role."
            )
        else:
            subject = "Your author role request was rejected"
            message = (
                f"Hello {user.first_name},\n\n"
                "Your request to become an author was rejected.\n"
                f"Reason: {reason}"
            )

        try:
            EmailManager().send(subject, message, [email])
        except (OSError, KeyError, ValueError, smtplib.SMTPException):
            current_app.logger.exception(
                "Role decision was applied, but the notification email failed"
            )
            return jsonify(
                message=(
                    "The decision was applied, but the email could not be sent. "
                    "The request remains available so the email can be retried."
                )
            ), 502

        red.delete(request_key)
        broadcast(
            {"type": "request_decided", "email": email, "decision": decision}
        )
        return jsonify(
            message=(
                "Request approved. The user's sessions were ended; "
                "they must log in again."
                if decision == "approved"
                else "Request rejected and the user was notified by email."
            )
        ), 200

    return bp