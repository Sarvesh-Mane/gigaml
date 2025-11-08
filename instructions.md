# GigaML Test – Rapid MVP Starter Kit

This repo is optimized for a 30‑min AI‑assisted MVP (Part 1) and a no‑AI manual extension (Part 2).

## Folder Layout
```
gigaml_mvp_starter/
├── instructions.md
├── README.md
├── .gitignore
├── backend/
│   ├── app.py
│   ├── utils.py
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── index.html
    ├── script.js
    └── styles.css
```

## Part 1 Flow (30 min)
1. Run backend
   ```bash
   cd backend
   python -m venv venv && venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env  # put keys if needed
   python app.py
   ```
   Health check: http://127.0.0.1:5000/health

2. Run frontend (no build step)
   - Open `frontend/index.html` in the browser (double‑click).
   - Try a request with the input box → “Send”

3. If the problem needs an LLM API:
   - Put your key(s) in `backend/.env`
   - Un‑comment code blocks in `app.py` under `/llm` and implement the provider you’re allowed to use.

## Part 2 Flow (manual coding)
- Add validations, error handling, extra endpoints, or simple persistence.
- No AI allowed: keep code simple and well‑commented. Commit small deltas if git is allowed.

## Common Snippets
### cURL smoke tests
```bash
curl http://127.0.0.1:5000/health
curl -X POST http://127.0.0.1:5000/ask -H "Content-Type: application/json" -d "{\"q\": \"hello\"}"
```

### CORS quick‑fix (already enabled)
```python
from flask_cors import CORS
CORS(app)
```

### Simple in‑memory store example
```python
DB = []
# POST /save  { "text": "..." }
# GET  /items
```


