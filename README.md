# Siebel script editor

A web editor for Siebel server scripts, built for Siebel CRM 23.12. The backend is Python (FastAPI). The pages are HTML and JavaScript with the Monaco editor. There is no compile or Node build step.

> Status: starter code, not yet tested against a Siebel server. Use a development environment.

## Quick start (demo mode, with uv)

No Gerrit or Siebel server is needed. Data is fake and kept in memory.

    uv venv --python 3.12
    uv pip install -r requirements.txt
    uv run python demo.py

Open http://localhost:8000/login and sign in with `demo` / `demo`. Select **Demo Server**, use `demo` / `demo` again, type any workspace name, then open **Demo Order Service** > **SubmitOrder**. Demo mode accepts a known password, so keep it on your own machine.

To run against your own servers, follow Install, Configure and Run below. With uv, the run command is:

    uv run uvicorn editor.main:app --host 127.0.0.1 --port 8000

## eScript checks

Opening an object checks all its methods. Each method shows an issue count or a tick. Open a method to see underlined lines and suggestions, which refresh as you type.

The rules come from [EscriptSifAnalyser](https://github.com/GautamDMan/EscriptSifAnalyser) (MIT, in `sifa/`). They are pattern-based and do not replace compiling in Siebel.

## Local AI with Foundry Local (optional)

Install Foundry Local using Microsoft's documentation, then:

    foundry model ls
    foundry model download <model>
    foundry model load <model>
    foundry server start --port 5273

Add to `.env`, then restart the editor:

    FOUNDRY_URL=http://127.0.0.1:5273
    FOUNDRY_MODEL=<full model ID>

- **AI review** lists bugs and risks in the side panel.
- **AI fix** shows the proposed code next to yours.
- **Apply AI fix** puts the whole proposal in the editor. Nothing reaches Siebel until you click **Push to Siebel**.

Only a model server on this machine is accepted. Check every answer, because models can be wrong.

## AI skills

Markdown files in `skills/` are Siebel guidance sent to whichever local model is loaded. The first line lists keywords (`keywords: GetBusComp, ExecuteQuery`, or `*` for always); a file is included when a keyword appears in the script or your request. Add your team's standards as new files. No restart is needed. Keep them short, because small models have limited context.

**AI change** asks what you want changed and shows the result for comparison before you apply it.

## Compare workspaces

Open an object, click **Compare**, then enter the other workspace and object name. Each method is marked same, different or only on one side. Click one to see the differences. Comparing changes nothing in Siebel.

## Requirements

- Python 3.10 or later
- Siebel REST API and workspaces enabled, and network access to the Siebel server
- A Gerrit account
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
| `GERRIT_URL` | Gerrit web address (https) |
| `GERRIT_CA_BUNDLE` | Optional CA certificate file for Gerrit |
| `ALLOWED_GIT_USERS` | Comma-separated usernames who can sign in |
| `ADMIN_GIT_USERS` | Users who can add or remove servers. List them in `ALLOWED_GIT_USERS` too |
| `SIEBEL_CA_BUNDLE` | Optional CA certificate file for a private CA |
| `FOUNDRY_URL` | Optional local model server address |
| `FOUNDRY_MODEL` | Optional model ID for AI review and fix |

Sign in with your Gerrit username and the HTTP password or token from your Gerrit settings.

Do not commit `.env`.

## Run

    uvicorn editor.main:app --host 127.0.0.1 --port 8000

Open http://localhost:8000.

## Use

1. Sign in with your Gerrit account.
2. As an admin, add a server: a name and its REST URL, such as `https://host:port/siebel/v1.0`.
3. Select the server and enter your Siebel username and password.
4. Create a developer workspace in Web Tools and type its name in the editor.
5. Find an object, open a method and edit it.
6. Click **Review changes**, then **Push to Siebel**.
7. Checkpoint and deliver in Web Tools.

## Project layout

| Path | Purpose |
|---|---|
| `editor/main.py` | App setup and pages |
| `editor/config.py` | Settings |
| `sifa/` | eScript analysis rules |
| `editor/routes/` | Web API, one file per area |
| `editor/auth/` | Gerrit sign-in and sessions |
| `editor/siebel/` | REST client, script rules, workspaces |
| `editor/servers.py` | Server storage |
| `editor/static/` | HTML, CSS and JavaScript |

## Limitations

- Edits existing server script methods only. No new or deleted methods, browser scripts or web templates.
- Object search returns the first 100 matches, and one object lists up to 100 methods.
- Pushes to `MAIN` are blocked.
- Sessions are held in memory and last up to 8 hours. A restart signs everyone out.
- Local use only as configured. Shared hosting needs HTTPS, secure cookies, your hostname in the allowed hosts in `editor/main.py` and sign-in rate limiting.

## Troubleshooting

| Message | Check |
|---|---|
| Gerrit rejected that username or password | HTTP password or token, and its expiry |
| This Gerrit user is not allowed | `ALLOWED_GIT_USERS` |
| Siebel returned 401 or 403 | Siebel login and REST access |
| Siebel returned 404 | REST URL and workspace name |
| Cannot reach Siebel | Network, port and certificate |
| Set FOUNDRY_MODEL | Add the model ID to `.env` and restart |
| Foundry Local request failed | Server running, port matches `FOUNDRY_URL`, model loaded |

## Upgrading to 26.x

Add an Open Integration provider in `editor/siebel/workspace.py` for create, checkpoint and deliver, then add the matching routes and buttons. Retest browsing and pushing after the upgrade.
