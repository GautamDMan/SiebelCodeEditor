# Siebel script editor (starter for 23.12)

    python -m venv .venv
    .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env          # Linux/macOS: cp
    uvicorn app:app --host 127.0.0.1 --port 8000

Open http://localhost:8000.

- Sign in with a Git token, then pick a server and enter your Siebel login. Passwords stay in memory only.
- Local use only as configured. Put it behind HTTPS before sharing it.
- Edits existing server script methods. It does not create or delete methods, or edit web templates.
- Create, checkpoint and deliver workspaces in Web Tools.
- Not yet tested against a Siebel server. Try it in a development environment with a throwaway workspace.
- The browser loads Monaco from cdnjs, so it needs internet access.
