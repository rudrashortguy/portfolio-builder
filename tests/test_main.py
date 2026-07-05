import zipfile
import io
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_build_success(monkeymodule):
    class FakeUser:
        status_code = 200

        def json(self):
            return {"login": "testuser", "avatar_url": "", "bio": "Test bio"}

        def raise_for_status(self):
            pass

    class FakeRepos:
        status_code = 200

        def json(self):
            return [
                {
                    "name": "my-project",
                    "description": "A test project",
                    "stargazers_count": 5,
                    "forks_count": 2,
                    "html_url": "https://github.com/testuser/my-project",
                }
            ]

        def raise_for_status(self):
            pass

    async def fake_get(*args, **kwargs):
        if "repos" in str(args):
            return FakeRepos()
        return FakeUser()

    import backend.main as mod
    monkeymodule.setattr(mod.httpx.AsyncClient, "get", fake_get)

    resp = client.post("/api/build", json={"username": "testuser"})
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/zip"

    zf = zipfile.ZipFile(io.BytesIO(resp.content))
    assert "portfolio.html" in zf.namelist()
    assert "README.md" in zf.namelist()
    html = zf.read("portfolio.html").decode()
    assert "testuser" in html
    assert "my-project" in html


def test_build_not_found(monkeymodule):
    class Fake404:
        status_code = 404

        def raise_for_status(self):
            raise Exception("404")

    async def fake_get(*args, **kwargs):
        return Fake404()

    import backend.main as mod
    monkeymodule.setattr(mod.httpx.AsyncClient, "get", fake_get)

    resp = client.post("/api/build", json={"username": "nobody"})
    assert resp.status_code == 404
