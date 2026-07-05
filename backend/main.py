import io
import zipfile
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import httpx
from jinja2 import Template

app = FastAPI(title="Portfolio Builder")

PORTFOLIO_TEMPLATE = Template("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ username }} - Portfolio</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen">
    <div class="max-w-4xl mx-auto px-4 py-12">
        <div class="text-center mb-12">
            <img src="{{ avatar }}" alt="{{ username }}" class="w-24 h-24 rounded-full mx-auto mb-4">
            <h1 class="text-4xl font-bold text-gray-900">{{ username }}</h1>
            <p class="text-gray-600 mt-2">{{ bio or '' }}</p>
        </div>
        <div class="grid gap-6 md:grid-cols-2">
            {% for repo in repos %}
            <div class="bg-white rounded-xl shadow-sm p-6 border border-gray-100">
                <h3 class="text-lg font-semibold text-gray-900">{{ repo.name }}</h3>
                <p class="text-gray-600 text-sm mt-2">{{ repo.description or 'No description' }}</p>
                <div class="flex gap-4 mt-4 text-sm text-gray-500">
                    <span>⭐ {{ repo.stars }}</span>
                    <span>⑂ {{ repo.forks }}</span>
                </div>
                <a href="{{ repo.html_url }}" target="_blank"
                   class="inline-block mt-4 text-blue-600 hover:text-blue-800 text-sm font-medium">
                    View on GitHub →
                </a>
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
""")

class BuildRequest(BaseModel):
    username: str

@app.post("/api/build")
async def build(req: BuildRequest):
    async with httpx.AsyncClient() as client:
        user_resp = await client.get(f"https://api.github.com/users/{req.username}")
        if user_resp.status_code == 404:
            raise HTTPException(404, "User not found")
        user_resp.raise_for_status()
        user_data = user_resp.json()

        repos_resp = await client.get(f"https://api.github.com/users/{req.username}/repos?per_page=50&sort=updated")
        repos_resp.raise_for_status()
        repos_data = repos_resp.json()

    repos = [
        dict(name=r["name"], description=r["description"],
             stars=r["stargazers_count"], forks=r["forks_count"],
             html_url=r["html_url"])
        for r in repos_data
    ]

    html = PORTFOLIO_TEMPLATE.render(
        username=req.username,
        avatar=user_data.get("avatar_url", ""),
        bio=user_data.get("bio", ""),
        repos=repos,
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("portfolio.html", html)
        zf.writestr("README.md", f"# {req.username}'s Portfolio\n\nAuto-generated portfolio.\n")
    buf.seek(0)

    return Response(content=buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f"attachment; filename={req.username}-portfolio.zip"})
