import pytest

from secret_santa_telegram_bot.draw import draw_assignments, validate_assignments

PARTICIPANTS = ("Ana", "Bruno", "Clara")


@pytest.mark.parametrize("previous", [None, {}, {"Ana": "Bruno"}])
def test_draw_gives_and_receives_once(previous):
    result = draw_assignments(PARTICIPANTS, previous)

    assert result.keys() == set(PARTICIPANTS)
    assert set(result.values()) == set(PARTICIPANTS)
    for giver, recipient in result.items():
        assert giver != recipient
        assert recipient != (previous or {}).get(giver)


def test_draw_rejects_impossible_restrictions():
    with pytest.raises(ValueError, match="impiden completar el sorteo"):
        draw_assignments(("Ana", "Bruno"), {"Ana": "Bruno"})


def test_validator_accepts_a_valid_draw():
    validate_assignments(
        {"Ana": "Clara", "Bruno": "Ana", "Clara": "Bruno"},
        PARTICIPANTS,
        {"Ana": "Bruno"},
    )


@pytest.mark.parametrize(
    "result",
    [
        pytest.param({"Ana": "Clara", "Bruno": "Ana"}, id="missing-giver"),
        pytest.param(
            {"Ana": "Clara", "Bruno": "Clara", "Clara": "Ana"}, id="shared-recipient"
        ),
        pytest.param(
            {"Ana": "Clara", "Bruno": "Ana", "Clara": "Damián"}, id="unknown-recipient"
        ),
        pytest.param(
            {"Ana": "Ana", "Bruno": "Clara", "Clara": "Bruno"}, id="self-assignment"
        ),
        pytest.param(
            {"Ana": "Bruno", "Bruno": "Clara", "Clara": "Ana"}, id="repeated-assignment"
        ),
    ],
)
def test_validator_rejects_invalid_draws(result):
    with pytest.raises(ValueError, match="participante|año anterior"):
        validate_assignments(result, PARTICIPANTS, {"Ana": "Bruno"})
