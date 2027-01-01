# Screenshots Checklist

Add your 5 real screenshots captured from Ubuntu / WSL here using these filenames so they display automatically in `README.md`:

1. `1_ollama_test.png` — Output of `ollama list` and the reply from the `curl` request to `http://127.0.0.1:11434/api/generate`.
2. `2_docs_crud.png` — `http://localhost:8000/docs` showing all endpoints and one successful CRUD request.
3. `3_ai_ask_history.png` — A question with its answer from `POST /ai/ask`, and the same row in `GET /ai/history`.
4. `4_systemctl_restart.png` — Output of `systemctl status local-ai-api` after `sudo systemctl kill -s SIGKILL local-ai-api` and `sleep 5` (showing a new `Main PID`).
5. `5_journalctl_logs.png` — Output of `journalctl -u local-ai-api -n 30 --no-pager` showing your API requests.
