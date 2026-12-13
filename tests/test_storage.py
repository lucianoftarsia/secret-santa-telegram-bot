import pytest

from secret_santa_telegram_bot.storage import (
    RESTRICTIONS_FILE,
    RESULTS_FILE,
    load_restrictions,
    load_results,
    promote_results,
    save_results,
)

RESULT = {"Ana": "Clara", "Bruno": "Ana", "Clara": "Bruno"}


def test_restrictions_are_optional(tmp_path):
    assert load_restrictions(tmp_path) == {}


def test_save_preserves_previous_restrictions(tmp_path):
    restrictions = tmp_path / RESTRICTIONS_FILE
    restrictions.write_text('{"Ana":"Bruno"}\n', encoding="utf-8")
    original = restrictions.read_bytes()

    save_results(RESULT, tmp_path)

    assert load_results(tmp_path / RESULTS_FILE) == RESULT
    assert restrictions.read_bytes() == original


def test_save_can_refuse_to_overwrite_an_existing_draw(tmp_path):
    save_results(RESULT, tmp_path)
    other_result = {"Ana": "Bruno", "Bruno": "Clara", "Clara": "Ana"}

    with pytest.raises(FileExistsError):
        save_results(other_result, tmp_path, replace_existing=False)

    assert load_results(tmp_path / RESULTS_FILE) == RESULT


def test_rollover_replaces_restrictions_and_consumes_result(tmp_path):
    (tmp_path / RESTRICTIONS_FILE).write_text('{"Ana":"Bruno"}', encoding="utf-8")
    save_results(RESULT, tmp_path)

    promote_results(tmp_path)

    assert load_restrictions(tmp_path) == RESULT
    assert not (tmp_path / RESULTS_FILE).exists()


@pytest.mark.parametrize(
    ("contents", "error"),
    [
        pytest.param(None, FileNotFoundError, id="missing"),
        pytest.param('{"Ana":', ValueError, id="malformed-json"),
        pytest.param('{"Ana":"Ana","Bruno":"Bruno"}', ValueError, id="invalid-draw"),
        pytest.param(
            '{"Ana":"Bruno","Ana":"Bruno","Bruno":"Ana"}',
            ValueError,
            id="duplicate-giver",
        ),
    ],
)
def test_failed_rollover_preserves_restrictions(tmp_path, contents, error):
    restrictions = tmp_path / RESTRICTIONS_FILE
    restrictions.write_text('{"Ana":"Bruno"}', encoding="utf-8")
    original = restrictions.read_bytes()
    if contents is not None:
        (tmp_path / RESULTS_FILE).write_text(contents, encoding="utf-8")

    with pytest.raises(error):
        promote_results(tmp_path)

    assert restrictions.read_bytes() == original
