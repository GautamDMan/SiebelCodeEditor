# Siebel script editor

A web editor for Siebel server scripts, built for Siebel CRM 23.12. The backend is Python (FastAPI). The pages are HTML and JavaScript with the Monaco editor. There is no compile or Node build step.

> Status: starter code, not yet tested against a Siebel server. Use a development environment.

## Requirements

- Python 3.10 or later
- Siebel REST API and workspaces enabled, and network access to the Siebel server
- A GitHub, GitHub Enterprise or GitLab personal access token
- Internet access from the browser (Monaco loads from cdnjs)

## Install

    python -m venv .venv
    .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env          # Linux/macOS: cp

## Configure

Edit `.env`:

| Setting | Meaning |
|---|---|
| `GIT_API_URL` | `https://api.github.com`, `https://HOST/api/v3` (GitHub Enterprise) or `https://HOST/api/v4` (GitLab) |
| `ALLOWED_GIT_USERS` | Comma-separated usernames who can sign in |
| `ADMIN_GIT_USERS` | Users who can add or remove servers. List them in `ALLOWED_GIT_USERS` too |
| `SIEBEL_CA_BUNDLE` | Optional CA certificate file for a private CA |

A GitLab token needs the `read_user` scope. A GitHub token needs no repository write access.

Do not commit `.env`.

## Run

    uvicorn app:app --host 127.0.0.1 --port 8000

Open http://localhost:8000.

## Use

1. Sign in with your Git token.
2. As an admin, add a server: a name and its REST URL, such as `https://host:port/siebel/v1.0`.
3. Select the server and enter your Siebel username and password.
4. Create a developer workspace in Web Tools and type its name in the editor.
5. Find an object, open a method and edit it.
6. Click **Review changes**, then **Push to Siebel**.
7. Checkpoint and deliver in Web Tools.

## Project layout

| File | Purpose |
|---|---|
| `app.py` | Web routes, sign-in and sessions |
| `siebel.py` | Siebel REST calls |
| `workspace.py` | Workspace lifecycle (manual on 23.12) |
| `static/login.html` | Sign-in and server selection |
| `static/index.html` | Editor |
| `servers.json` | Saved servers, created by the app |

## Limitations

- Edits existing server script methods only. No new or deleted methods, browser scripts or web templates.
- Object search returns the first 100 matches, and one object lists up to 100 methods.
- Pushes to `MAIN` are blocked.
- Sessions are held in memory and last up to 8 hours. A restart signs everyone out.
- Local use only as configured. Shared hosting needs HTTPS, secure cookies, your hostname in the allowed hosts in `app.py` and sign-in rate limiting.

## Troubleshooting

| Message | Check |
|---|---|
| Git rejected that token | Token expiry and `GIT_API_URL` |
| This Git user is not allowed | `ALLOWED_GIT_USERS` |
| Siebel returned 401 or 403 | Siebel login and REST access |
| Siebel returned 404 | REST URL and workspace name |
| Cannot reach Siebel | Network, port and certificate |

## Upgrading to 26.x

Add an Open Integration provider in `workspace.py` for create, checkpoint and deliver, then add the matching routes and buttons. Retest browsing and pushing after the upgrade.
