import os
from pathlib import Path

import requests
from dotenv import dotenv_values


class TelegramError(RuntimeError):
    """A Telegram Bot API request failed or returned an unexpected response."""


def load_bot_token(path: Path = Path(".env")) -> str:
    key = "TELEGRAM_BOT_TOKEN"
    token = os.getenv(key) or dotenv_values(path).get(key)
    if not token or not token.strip():
        raise ValueError(f"Configurá {key} en el archivo .env del proyecto.")
    return token.strip()


def _request(method: str, *, token: str, data: dict[str, str | int]) -> object:
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/{method}",
            json=data,
            timeout=10,
            allow_redirects=False,
        )
    except requests.RequestException:
        raise TelegramError("No se pudo completar la solicitud a Telegram.") from None

    if not 200 <= response.status_code < 300:
        raise TelegramError(f"Telegram devolvió el estado HTTP {response.status_code}.")

    try:
        return response.json()
    except ValueError:
        raise TelegramError("Telegram devolvió una respuesta inválida.") from None


def send_message(chat_id: str, message: str, *, token: str) -> None:
    payload = _request(
        "sendMessage", token=token, data={"chat_id": chat_id, "text": message}
    )
    if not isinstance(payload, dict) or payload.get("ok") is not True:
        raise TelegramError("Telegram no confirmó el envío del mensaje.")


def list_private_chats(*, token: str) -> dict[str, str]:
    payload = _request("getUpdates", token=token, data={"timeout": 1})
    if not isinstance(payload, dict) or payload.get("ok") is not True:
        raise TelegramError("Telegram no pudo consultar las actualizaciones.")

    updates = payload.get("result")
    if not isinstance(updates, list):
        raise TelegramError("Telegram devolvió una lista de actualizaciones inválida.")

    chats: dict[str, str] = {}
    for update in updates:
        message = update.get("message") if isinstance(update, dict) else None
        chat = message.get("chat") if isinstance(message, dict) else None
        if not isinstance(chat, dict) or chat.get("type") != "private":
            continue

        chat_id = chat.get("id")
        if not isinstance(chat_id, int):
            continue

        names = (chat.get("first_name"), chat.get("last_name"))
        name = " ".join(
            part.strip() for part in names if isinstance(part, str) and part.strip()
        )
        chats[str(chat_id)] = name or "Sin nombre"

    return chats
