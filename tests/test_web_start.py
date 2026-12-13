from fundspace.web import start


def test_web_runner_uses_loopback_and_fixed_local_port(monkeypatch):
    from fundspace.storage import migration
    import uvicorn

    calls = []
    monkeypatch.setattr(migration, "main", lambda: 0)
    monkeypatch.setattr(uvicorn, "run", lambda app, **options: calls.append((app, options)))
    assert start.main() == 0
    app, options = calls[0]
    assert app == "fundspace.api_server:app"
    assert options["host"] == "127.0.0.1"
    assert options["port"] == 8501
    assert options["proxy_headers"] is False


def test_web_runner_stops_when_storage_preparation_fails(monkeypatch):
    from fundspace.storage import migration
    import uvicorn

    monkeypatch.setattr(migration, "main", lambda: 1)
    monkeypatch.setattr(uvicorn, "run", lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("server must not start")))
    assert start.main() == 1
