from flask_sock import Sock
import json
from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt, decode_token
from redis import Redis
import threading
import traceback

from Help.roles import role_required
from Models.userModel import UserRole

admin_clients = set()
clients_lock = threading.Lock()

REQUEST_TTL = 3600
PREFIX = "requests:"


def create_request_blueprint(
    red: Redis,
    sock: Sock
) -> Blueprint:
    bp = Blueprint("request", __name__, url_prefix="/api/request")

    admin_only = role_required(red, UserRole.admin)
    reader_only = role_required(red, UserRole.reader)


    def list_requests():
        emails = [
            (k.decode() if isinstance(k, bytes) else k)[len(PREFIX):]
            for k in red.scan_iter(f"{PREFIX}*")
        ]

        return emails


    def broadcast(payload: dict):
        message = json.dumps(payload)
        with clients_lock:
            clients = list(admin_clients)
        print("broadcast ka", len(clients), "klijenata")
        for ws in clients:
            try:
                ws.send(message)
            except Exception as e:
                print("send greska:", e)
                with clients_lock:
                    admin_clients.discard(ws)

    @sock.route("/ws/requests")
    def requests_socket(ws):
        with clients_lock:
            admin_clients.add(ws)

        try:
            while True:
                ws.receive()
        except Exception:
            pass
        finally:
            with clients_lock:
                admin_clients.discard(ws)



    @bp.get("")
    @admin_only
    def get_requests():
        try:
            emails = list_requests()
            return jsonify(emails), 200
        except Exception:
            traceback.print_exc()
            raise



    @bp.post("")
    @reader_only
    def promote_request():
        jti = get_jwt()["jti"]
        user = red.hgetall(f"session:{jti}")

        if not user:
            return jsonify({"error": "Sesija ne postoji"}), 401

        email = user["email"]

        created = red.set(f"{PREFIX}{email}", "pending", nx=True, ex=REQUEST_TTL)
        if not created:
            return jsonify({"error": "Zahtev je već poslat"}), 409

        broadcast({"type": "new_request", "email": email})

        return jsonify({"message": "Zahtev poslat"}), 201
    
    return bp