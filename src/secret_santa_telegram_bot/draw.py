from collections.abc import Iterable, Mapping
from random import shuffle


def draw_assignments(
    participants: Iterable[str],
    previous_assignments: Mapping[str, str] | None = None,
) -> dict[str, str]:
    names = tuple(participants)
    if len(names) < 2 or len(set(names)) != len(names):
        raise ValueError(
            "El sorteo requiere al menos dos participantes con nombres únicos."
        )

    previous = previous_assignments if previous_assignments is not None else {}
    available = set(names)
    assignments: dict[str, str] = {}

    def assign(index: int) -> bool:
        if index == len(names):
            return True

        giver = names[index]
        excluded = {giver, previous.get(giver)}
        candidates = [
            name for name in names if name in available and name not in excluded
        ]
        shuffle(candidates)

        for recipient in candidates:
            assignments[giver] = recipient
            available.remove(recipient)
            if assign(index + 1):
                return True
            available.add(recipient)
            del assignments[giver]

        return False

    if not assign(0):
        raise ValueError("Las restricciones impiden completar el sorteo.")
    return assignments


def validate_assignments(
    assignments: Mapping[str, str],
    participants: Iterable[str] | None = None,
    previous_assignments: Mapping[str, str] | None = None,
) -> None:
    givers = set(assignments)
    expected = givers if participants is None else set(participants)
    if (
        len(expected) < 2
        or givers != expected
        or set(assignments.values()) != expected
        or any(
            not giver.strip() or not recipient.strip() or giver == recipient
            for giver, recipient in assignments.items()
        )
    ):
        raise ValueError(
            "Cada participante debe regalar y recibir una vez, de otra persona."
        )

    if previous_assignments is not None and any(
        previous_assignments.get(giver) == recipient
        for giver, recipient in assignments.items()
    ):
        raise ValueError("El resultado repite una asignación del año anterior.")
