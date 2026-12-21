import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR.parent / "secrets.env"

class EmailManager:
    def __init__(self, env_path: str = env_path):
        if not os.path.exists(env_path):
            raise FileNotFoundError(f"Fajl {env_path} ne postoji")

        config = dotenv_values(env_path)

        self.host = config["SMTP_HOST"]
        self.port = int(config["SMTP_PORT"])
        self.user = config["SMTP_USER"]
        self.password = config["SMTP_PASSWORD"]
        self.sender = config.get("SMTP_FROM") or self.user

    def send(self, subject: str, body: str, recipients: list[str]) -> None:
        if not recipients:
            raise ValueError("Lista primaoca je prazna")

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.sender
        msg["To"] = ", ".join(recipients)
        msg.set_content(body)

        if self.port == 465:
            with smtplib.SMTP_SSL(self.host, self.port) as server:
                server.login(self.user, self.password)
                server.send_message(msg, to_addrs=recipients)
        else:
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(msg, to_addrs=recipients)


if __name__ == "__main__":
    sender = EmailManager()
    #sender.send("Test", "Ovo je test poruka.", ["primalac@example.com"])