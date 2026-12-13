import os
from pathlib import Path

import requests
from dotenv import dotenv_values


class TelegramError(RuntimeError):
    """Telegram did not confirm delivery of the message."""


def load_bot_token(path: Path = Path(".env")) -> str:
    key = "TELEGRAM_BOT_TOKEN"
    token = os.getenv(key) or dotenv_values(path).get(key)
    if not token or not token.strip():
        raise ValueError(f"Configurá {key} en el archivo .env del proyecto.")
    return token.strip()


def send_message(chat_id: str, message: str, *, token: str) -> None:
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": message},
            timeout=10,
            allow_redirects=False,
        )
    except requests.RequestException:
        raise TelegramError("No se pudo completar la solicitud a Telegram.") from None

    if not 200 <= response.status_code < 300:
        raise TelegramError(f"Telegram devolvió el estado HTTP {response.status_code}.")

    try:
        payload = response.json()
    except ValueError:
        raise TelegramError("Telegram devolvió una respuesta inválida.") from None

    if not isinstance(payload, dict) or payload.get("ok") is not True:
        raise TelegramError("Telegram no confirmó el envío del mensaje.")
