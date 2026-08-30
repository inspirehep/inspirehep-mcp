"""Tests for the INSPIRE API HTTP status and JSON payload contract."""

import asyncio

import pytest

import server


class FakeClient:
    def __init__(self, response):
        self.response = response

    async def get(self, *args, **kwargs):
        return self.response


class FakeResponse:
    def __init__(self, payload=None, error=None, status_code=200):
        self.payload = payload
        self.error = error
        self.status_code = status_code

    def json(self):
        if self.error:
            raise self.error
        return self.payload


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_returns_object_json_from_success_response(monkeypatch):
    payload = {"hits": {"hits": []}}
    response = FakeResponse(payload=payload)
    monkeypatch.setattr(server, "_get_client", lambda: FakeClient(response))

    assert await server._get_json("literature") == payload


def test_rejects_redirect_response(monkeypatch):
    response = FakeResponse(payload={}, status_code=302)
    monkeypatch.setattr(server, "_get_client", lambda: FakeClient(response))

    with pytest.raises(server.InspireError, match="HTTP 302"):
        asyncio.run(server._get_json("literature"))


def test_rejects_invalid_json_in_success_response(monkeypatch):
    response = FakeResponse(error=ValueError("invalid JSON"))
    monkeypatch.setattr(server, "_get_client", lambda: FakeClient(response))

    with pytest.raises(server.InspireError, match="invalid JSON"):
        asyncio.run(server._get_json("literature"))


def test_rejects_non_object_json_in_success_response(monkeypatch):
    response = FakeResponse(payload=[])
    monkeypatch.setattr(server, "_get_client", lambda: FakeClient(response))

    with pytest.raises(server.InspireError, match="JSON object"):
        asyncio.run(server._get_json("literature"))
