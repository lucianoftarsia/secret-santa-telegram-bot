import argparse
import sys
from collections.abc import Mapping
from pathlib import Path

from .draw import draw_assignments, validate_assignments
from .storage import (
    RESULTS_FILE,
    load_participants,
    load_restrictions,
    load_results,
    save_results,
)
from .telegram import TelegramError, list_private_chats, load_bot_token, send_message


def _list_chats(_args: argparse.Namespace) -> int:
    chats = list_private_chats(token=load_bot_token())
    if not chats:
        print("No hay chats privados en las actualizaciones pendientes.")

    for chat_id, name in chats.items():
        display_name = "".join(char if char.isprintable() else " " for char in name)
        print(f"{display_name} ({chat_id})")
    return 0


def _send_messages(
    participants: Mapping[str, str], messages: Mapping[str, str], *, token: str
) -> int:
    sent = 0
    for name, chat_id in participants.items():
        try:
            send_message(chat_id, messages[name], token=token)
        except TelegramError as error:
            print(f"Envío sin confirmar para {name}. {error}", file=sys.stderr)
        else:
            sent += 1

    print(f"Telegram confirmó {sent} de {len(participants)} envíos.")
    return int(sent != len(participants))


def _test_delivery(_args: argparse.Namespace) -> int:
    participants = load_participants()
    if not participants:
        raise ValueError("No hay participantes en la lista.")

    messages = {
        name: (
            f"Hola {name}. Este es un mensaje de prueba del amigo invisible. "
            "Queremos comprobar que todos puedan recibir los mensajes del bot."
        )
        for name in participants
    }
    return _send_messages(participants, messages, token=load_bot_token())


def _run_draw(_args: argparse.Namespace) -> int:
    participants = load_participants()
    restrictions = load_restrictions()

    try:
        assignments = load_results()
    except FileNotFoundError:
        assignments = draw_assignments(participants, restrictions)
        new_draw = True
    else:
        new_draw = False

    validate_assignments(assignments, participants, restrictions)
    token = load_bot_token()
    if new_draw:
        save_results(assignments, replace_existing=False)
        print(f"Sorteo guardado en {RESULTS_FILE}.")
    else:
        print(f"Reenviando las asignaciones guardadas en {RESULTS_FILE}.")

    messages = {
        name: (
            f"Hola {name}, soy el bot del amigo invisible. Esta es la asignación definitiva. "
            f"Este año te toca regalarle a {recipient}."
        )
        for name, recipient in assignments.items()
    }
    return _send_messages(participants, messages, token=token)


def _validate_result(args: argparse.Namespace) -> int:
    try:
        validate_assignments(
            load_results(args.resultado), load_participants(), load_restrictions()
        )
    except (OSError, TypeError, ValueError):
        print("El resultado del sorteo no es válido.")
        return 1

    print("El resultado del sorteo es válido.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Organiza un sorteo de amigo invisible por Telegram.",
    )
    commands = parser.add_subparsers(dest="comando")
    chats = commands.add_parser(
        "listar-chats",
        help="Muestra el nombre y chatID de los chats privados recientes.",
    )
    chats.set_defaults(run=_list_chats)
    test_delivery = commands.add_parser(
        "probar-envio", help="Manda un mensaje de prueba a cada participante."
    )
    test_delivery.set_defaults(run=_test_delivery)
    draw = commands.add_parser(
        "sortear", help="Valida, guarda y envía las asignaciones del sorteo."
    )
    draw.set_defaults(run=_run_draw)
    validate = commands.add_parser(
        "validar-resultado", help="Comprueba el sorteo sin revelar las asignaciones."
    )
    validate.add_argument(
        "resultado",
        type=Path,
        nargs="?",
        default=Path(RESULTS_FILE),
        help=f"Archivo del sorteo. Por defecto, {RESULTS_FILE}.",
    )
    validate.set_defaults(run=_validate_result)

    args = parser.parse_args()
    if args.comando is None:
        parser.print_help()
        return 0

    try:
        return args.run(args)
    except (OSError, TelegramError, TypeError, ValueError) as error:
        print(f"No se pudo completar el comando. {error}", file=sys.stderr)
        return 1
