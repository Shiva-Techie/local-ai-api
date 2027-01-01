# Local AI-Powered CRUD API

**Author:** Shiva-Techie

A Python backend built with FastAPI, SQLite (SQLAlchemy ORM), Ollama, and `systemd`. It provides full CRUD operations for notes, answers questions using a local Llama model without any paid API key, saves all Q&A history persistently in SQLite, and runs as a self-restarting Linux background service.

## Project Structure

```text
local-ai-api/
  app/
    __init__.py
    database.py
    models.py
    schemas.py
    ai.py
    main.py
  screenshots/
  local-ai-api.service
  requirements.txt
  README.md
  .gitignore
```

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check (`{"status": "ok"}`) |
| `POST` | `/notes` | Create a note (returns `201`) |
| `GET` | `/notes` | List all notes |
| `GET` | `/notes/{note_id}` | Get one note by ID (`404` if not found) |
| `PUT` | `/notes/{note_id}` | Update a note's title and content (`404` if not found) |
| `DELETE` | `/notes/{note_id}` | Delete a note (`404` if not found) |
| `POST` | `/ai/ask` | Send a question to the local Ollama model, save the Q&A pair, and return it (`503` if Ollama is unavailable) |
| `GET` | `/ai/history` | List all saved questions and answers |

## Model Used

- **Model:** `llama3.2:1b` (1.3 GB)
- **Why:** It is the recommended lightweight model in the course guide that runs comfortably on most laptops without requiring a GPU or a paid API key.

## How to Install and Run (Ubuntu / WSL)

### 1. Verify `systemd` and install prerequisites

```bash
ps -p 1 -o comm=
```

It should print `systemd`. If not on WSL, add the following to `/etc/wsl.conf`, run `wsl --shutdown` in PowerShell, and reopen Ubuntu:

```ini
[boot]
systemd=true
```

Install system tools and Ollama:

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip git curl zstd
curl -fsSL https://ollama.com/install.sh | sh
systemctl status ollama
```

### 2. Pull and test the Llama model

```bash
ollama pull llama3.2:1b
ollama list

curl http://127.0.0.1:11434/api/generate -d '{
  "model": "llama3.2:1b",
  "prompt": "In one sentence, what is an API?",
  "stream": false
}'
```

### 3. Set up the Python environment

```bash
cd ~/local-ai-api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Test locally with Uvicorn

```bash
uvicorn app.main:app --port 8000 --reload
```

Open `http://localhost:8000/docs` in your browser to test the CRUD endpoints, `/ai/ask`, and `/ai/history`. Stop the dev server with `Ctrl + C` before enabling the `systemd` service.

### 5. Run as a Linux `systemd` service

Check your Linux username with `whoami`, then replace `YOUR_USERNAME` in `local-ai-api.service` (3 places).

```bash
sudo cp local-ai-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api
systemctl status local-ai-api
```

### 6. Verify auto-restart and logs

```bash
sudo systemctl kill -s SIGKILL local-ai-api
sleep 5
systemctl status local-ai-api
journalctl -u local-ai-api -n 30 --no-pager
```

After 5 seconds, `systemctl status local-ai-api` should show `active (running)` with a new `Main PID`.

## Common Problems & One Problem I Faced

`<REPLACE_WITH_ONE_PROBLEM_YOU_ACTUALLY_FACED_AND_HOW_YOU_SOLVED_IT>`

Common troubleshooting checks:
- **Model not found (404) from Ollama:** Run `ollama list` and match the exact model name in `OLLAMA_MODEL`.
- **Connection refused on port 11434:** Run `sudo systemctl restart ollama`.
- **Service fails with "No module named...":** Ensure `ExecStart` in `local-ai-api.service` points to `venv/bin/uvicorn` inside your project folder.
- **Address already in use:** Stop any foreground `uvicorn` process still running on port `8000`.
- **Code changes not showing:** Run `sudo systemctl restart local-ai-api`.

## Screenshots

1. **Ollama model list and test response**
   ![Ollama list and curl reply](screenshots/1_ollama_test.png)

2. **FastAPI `/docs` page with endpoints and a successful request**
   ![FastAPI docs CRUD](screenshots/2_docs_crud.png)

3. **`/ai/ask` response and saved row in `/ai/history`**
   ![AI ask and history](screenshots/3_ai_ask_history.png)

4. **`systemctl status local-ai-api` after forced restart**
   ![systemctl restart status](screenshots/4_systemctl_restart.png)

5. **`journalctl` logs showing requests**
   ![journalctl logs](screenshots/5_journalctl_logs.png)
