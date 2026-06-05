"""
Lead Catcher — microservicio que recibe leads de un formulario, los valida y
los reenvía a n8n (que los guarda en Google Sheets y manda un email de bienvenida).

Flujo: formulario web → POST /lead (FastAPI valida) → webhook de n8n → Sheets + Gmail.

Si no hay N8N_WEBHOOK_URL configurada, los leads se guardan localmente en
data/leads.jsonl — así puedes probar el servicio sin tener n8n montado todavía.

Arranque local:
    uvicorn src.api:app --reload
    # luego abre http://127.0.0.1:8000
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path

try:
    import httpx
    from dotenv import load_dotenv
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import FileResponse
    from pydantic import BaseModel, field_validator
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "Falta una dependencia. Instala todo con:\n"
        "    pip install -r requirements.txt\n"
        f"Detalle: {exc}"
    )

BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_DIR = BASE_DIR / "public"
DATA_DIR = BASE_DIR / "data"
LEADS_FILE = DATA_DIR / "leads.jsonl"

load_dotenv(BASE_DIR / ".env")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = FastAPI(title="Lead Catcher", version="1.0.0")

# Permite que la landing envíe el formulario desde cualquier origen.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


class Lead(BaseModel):
    """Datos del formulario. Pydantic valida tipos y formato automáticamente."""

    name: str
    email: str
    message: str | None = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()

    @field_validator("email")
    @classmethod
    def email_valid(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("Email no válido")
        return v


def save_local(record: dict) -> None:
    """Respaldo: si no hay n8n, guardamos el lead en un .jsonl local."""
    DATA_DIR.mkdir(exist_ok=True)
    with LEADS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def forward_to_n8n(webhook: str, record: dict) -> bool:
    """Reenvía el lead al webhook de n8n. Devuelve True si n8n respondió OK."""
    try:
        resp = httpx.post(webhook, json=record, timeout=10)
        resp.raise_for_status()
        return True
    except httpx.HTTPError as exc:
        print(f"! n8n no respondió ({exc}); guardo el lead localmente.")
        return False


@app.get("/")
def index() -> FileResponse:
    """Sirve la landing con el formulario."""
    return FileResponse(PUBLIC_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/lead")
def create_lead(lead: Lead) -> dict:
    """Recibe un lead validado, lo reenvía a n8n o lo guarda en local."""
    record = {**lead.model_dump(), "received_at": datetime.now().isoformat(timespec="seconds")}

    webhook = os.getenv("N8N_WEBHOOK_URL")
    if webhook:
        forwarded = forward_to_n8n(webhook, record)
        if not forwarded:
            save_local(record)  # respaldo si n8n falla
        return {"ok": True, "forwarded": forwarded}

    # Sin n8n configurado: guardamos local para no perder el lead.
    save_local(record)
    return {"ok": True, "forwarded": False, "note": "Guardado local (sin N8N_WEBHOOK_URL)"}
