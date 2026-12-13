import json
import sys
from unittest.mock import Mock

import pytest
import requests

from secret_santa_telegram_bot import cli
from secret_santa_telegram_bot.storage import (
    PARTICIPANTS_FILE,
    RESTRICTIONS_FILE,
    RESULTS_FILE,
)

PARTICIPANTS = {"Ana": "101", "Bruno": "102", "Clara": "103"}


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token-ficticio")
    entries = [
        {"nombre": name, "chatID": chat_id} for name, chat_id in PARTICIPANTS.items()
    ]
    (tmp_path / PARTICIPANTS_FILE).write_text(json.dumps(entries), encoding="utf-8")
    return tmp_path


@pytest.fixture
def telegram_post(monkeypatch):
    response = Mock(status_code=200)
    response.json.return_value = {"ok": True}
    post = Mock(return_value=response)
    monkeypatch.setattr(requests, "post", post)
    return post


def test_probe_attempts_every_delivery_after_a_failure(
    project, telegram_post, monkeypatch, capsys
):
    monkeypatch.setattr(sys, "argv", ["amigo-invisible", "probar-envio"])
    response = telegram_post.return_value
    telegram_post.side_effect = [requests.Timeout(), response, response]

    assert cli.main() == 1

    payloads = [call.kwargs["json"] for call in telegram_post.call_args_list]
    assert [payload["chat_id"] for payload in payloads] == list(PARTICIPANTS.values())
    assert all("mensaje de prueba" in payload["text"] for payload in payloads)
    assert not (project / RESULTS_FILE).exists()
    output = capsys.readouterr()
    assert "2 de 3" in output.out
    assert "Envío sin confirmar para Ana" in output.err


def test_draw_retries_with_the_saved_assignments(project, telegram_post, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["amigo-invisible", "sortear"])
    (project / RESTRICTIONS_FILE).write_text('{"Ana":"Bruno"}', encoding="utf-8")
    result = project / RESULTS_FILE
    response = telegram_post.return_value

    def fail_first_send(*_args, **_kwargs):
        assert result.is_file()
        if telegram_post.call_count == 1:
            raise requests.Timeout()
        return response

    telegram_post.side_effect = fail_first_send
    assert cli.main() == 1
    saved = result.read_bytes()
    assignments = json.loads(saved)
    assert assignments["Ana"] == "Clara"
    first_calls = telegram_post.call_args_list.copy()
    assert len(first_calls) == len(PARTICIPANTS)
    for (name, chat_id), call in zip(PARTICIPANTS.items(), first_calls, strict=True):
        payload = call.kwargs["json"]
        assert payload["chat_id"] == chat_id
        assert f"te toca regalarle a {assignments[name]}." in payload["text"]

    monkeypatch.setattr(
        cli, "draw_assignments", Mock(side_effect=AssertionError("Nuevo sorteo"))
    )
    telegram_post.reset_mock(side_effect=True)
    assert cli.main() == 0
    assert result.read_bytes() == saved
    assert telegram_post.call_args_list == first_calls


@pytest.mark.parametrize(
    ("result", "exit_code", "verdict"),
    [
        ({"Ana": "Clara", "Bruno": "Ana", "Clara": "Bruno"}, 0, "es válido"),
        ({"Ana": "Bruno", "Bruno": "Clara", "Clara": "Ana"}, 1, "no es válido"),
    ],
)
def test_validate_prints_only_the_verdict(
    project, telegram_post, monkeypatch, capsys, result, exit_code, verdict
):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN")
    monkeypatch.setattr(
        sys, "argv", ["amigo-invisible", "validar-resultado", "otro.json"]
    )
    (project / RESTRICTIONS_FILE).write_text('{"Ana":"Bruno"}', encoding="utf-8")
    (project / "otro.json").write_text(json.dumps(result), encoding="utf-8")

    assert cli.main() == exit_code

    output = capsys.readouterr()
    assert output.out == f"El resultado del sorteo {verdict}.\n"
    assert not output.err
    telegram_post.assert_not_called()


def test_list_chats_shows_each_private_chat_once(telegram_post, monkeypatch, capsys):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token-ficticio")
    monkeypatch.setattr(sys, "argv", ["amigo-invisible", "listar-chats"])
    telegram_post.return_value.json.return_value = {
        "ok": True,
        "result": [
            {"message": {"chat": {"id": 101, "type": "private", "first_name": "Ana"}}},
            {"message": {"chat": {"id": -102, "type": "group", "title": "Grupo"}}},
            {"message": {"chat": {"id": 101, "type": "private", "first_name": "Ana"}}},
            {
                "message": {
                    "chat": {"id": 103, "type": "private", "first_name": "Clara"}
                }
            },
        ],
    }

    assert cli.main() == 0

    output = capsys.readouterr()
    assert output.out.splitlines() == ["Ana (101)", "Clara (103)"]
    assert not output.err
    assert telegram_post.call_args.args[0].endswith("/getUpdates")
    assert "offset" not in telegram_post.call_args.kwargs["json"]
