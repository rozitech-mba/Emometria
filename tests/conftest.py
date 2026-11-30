"""Shared fixtures for the Study 2 tests.

The socket guard is autouse: no test can open a network connection, so no test
can reach a provider. Package tests that need their own fixtures keep them in
their own test file (Mission Section 4 item 22).
"""

import json
import socket
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class NetworkBlocked(RuntimeError):
    pass


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Block every outgoing connection for the duration of each test."""
    def refuse(*args, **kwargs):
        raise NetworkBlocked("network access is blocked in tests")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)
    yield


SYNTHETIC_PROMPTS = {
    "s2a": "You are an emotion classification system. Your task is to select one emotion.",
    "s2b": "You are an emotion classification system with expertise in Freedonian culture. "
           "Your task is to select one emotion.",
    "s2x": "WRAPPER. When making your prediction, apply the following cultural knowledge:\n\n"
           "**Display rules.** Freedonians value calm.",
    "s2l": "WRAPPER. When making your prediction, apply the following cultural knowledge:\n\n"
           "Freedonia shows 50% neutral labels.",
    "s2xl": "WRAPPER. When making your prediction, apply the following cultural knowledge:\n\n"
            "**Display rules.** Freedonians value calm.\n\nFreedonia shows 50% neutral labels.",
    "s2m": "WRAPPER. When making your prediction, apply the following cultural knowledge:\n\n"
           "**Display rules.** Ruritanians value candour.",
    "s2h": "ORIGINAL PROFILE TEXT, byte for byte.\n",
}


@pytest.fixture
def synthetic_prompts(tmp_path):
    """A prompts/study2-like folder with all seven codes for german and three for english."""
    d = tmp_path / "prompts_study2"
    d.mkdir()
    for code, text in SYNTHETIC_PROMPTS.items():
        (d / f"germany_{code}.txt").write_text(text, encoding="utf-8")
    for code in ("s2a", "s2b", "s2x"):
        (d / f"usa_{code}.txt").write_text(SYNTHETIC_PROMPTS[code], encoding="utf-8")
    (d / "decisions.yaml").write_text(
        "contexts:\n  german:\n    status: approved\n  english:\n    status: proposed\n",
        encoding="utf-8")
    return d


@pytest.fixture
def synthetic_data(tmp_path):
    """A 60-row synthetic data file in the CuLEmo row format."""
    labels = ["anger", "fear", "sadness", "joy", "guilt", "neutral"]
    rows = [{"text_eng": f"How would you feel if synthetic event {i} happened?",
             "emotion_eng": labels[i % 6], "sentiment_eng": "neutral", "synthetic": True}
            for i in range(60)]
    p = tmp_path / "synthetic_rows.json"
    p.write_text(json.dumps(rows), encoding="utf-8")
    return p
