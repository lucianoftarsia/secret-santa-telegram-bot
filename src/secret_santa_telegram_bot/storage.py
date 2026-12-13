import json
from collections.abc import Mapping
from pathlib import Path
from tempfile import NamedTemporaryFile

from .draw import validate_assignments

PARTICIPANTS_FILE = "participantes.json"
RESTRICTIONS_FILE = "restricciones.json"
RESULTS_FILE = "resultados.json"


def load_participants(directory: Path = Path(".")) -> dict[str, str]:
    """Return participant names mapped to their Telegram chat IDs."""
    path = directory / PARTICIPANTS_FILE
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise TypeError(f"{path.name} debe contener una lista de participantes.")

    participants: dict[str, str] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise TypeError(
                f"Cada participante en {path.name} debe ser un objeto JSON."
            )
        name = entry.get("nombre")
        chat_id = entry.get("chatID")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Cada participante en {path.name} debe tener un nombre.")
        if not isinstance(chat_id, str) or not chat_id.strip():
            raise ValueError(
                f"Cada participante en {path.name} debe tener un chatID de texto."
            )
        if name in participants:
            raise ValueError(f"Los nombres de {path.name} deben ser únicos.")
        participants[name] = chat_id

    return participants


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    entries = dict(pairs)
    if len(entries) != len(pairs):
        raise ValueError("El JSON contiene claves duplicadas.")
    return entries


def _read_assignments(path: Path) -> dict[str, str]:
    entries = json.loads(
        path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object
    )
    if not isinstance(entries, dict) or any(
        not giver.strip() or not isinstance(recipient, str) or not recipient.strip()
        for giver, recipient in entries.items()
    ):
        raise ValueError(f"{path.name} debe asociar nombres con nombres.")
    return entries


def load_restrictions(directory: Path = Path(".")) -> dict[str, str]:
    try:
        return _read_assignments(directory / RESTRICTIONS_FILE)
    except FileNotFoundError:
        return {}


def load_results(path: Path = Path(RESULTS_FILE)) -> dict[str, str]:
    return _read_assignments(path)


def save_results(
    assignments: Mapping[str, str],
    directory: Path = Path("."),
    *,
    replace_existing: bool = True,
) -> None:
    results = dict(assignments)
    validate_assignments(results)

    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=directory,
        prefix=".resultados-",
        suffix=".tmp",
        delete_on_close=False,
    ) as temporary:
        json.dump(results, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
        temporary.close()
        path = directory / RESULTS_FILE
        temporary_path = Path(temporary.name)
        if replace_existing:
            temporary_path.replace(path)
        else:
            path.hardlink_to(temporary_path)


def promote_results(directory: Path = Path(".")) -> None:
    results_path = directory / RESULTS_FILE
    validate_assignments(load_results(results_path))
    results_path.replace(directory / RESTRICTIONS_FILE)
