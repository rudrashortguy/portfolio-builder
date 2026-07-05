# Portfolio Builder

Generates a React-style HTML portfolio from a GitHub username.

## How it works

1. Accepts a GitHub username via `POST /api/build`
2. Fetches user profile and repositories from the [GitHub REST API](https://docs.github.com/en/rest)
3. Renders a responsive portfolio page using [Jinja2](https://jinja.palletsprojects.com/) templates with Tailwind CSS
4. Returns the portfolio as a ZIP download

## API

```
POST /api/build
{"username": "octocat"}
→ 200 application/zip
```

## Tech

- **FastAPI** – HTTP server
- **httpx** – Async GitHub API client
- **Jinja2** – HTML templating
- **Tailwind CSS** – In-browser styling (CDN)
