from collections.abc import Iterable, Mapping
from itertools import permutations
from random import choice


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
    valid_arrangements = [
        recipients
        for recipients in permutations(names)
        if all(
            recipient != giver and recipient != previous.get(giver)
            for giver, recipient in zip(names, recipients, strict=True)
        )
    ]
    if not valid_arrangements:
        raise ValueError("Las restricciones impiden completar el sorteo.")

    return dict(zip(names, choice(valid_arrangements), strict=True))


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
