# 📥 Lead Catcher

> Recoge los leads de un formulario, los valida y los manda a Google Sheets + un email de bienvenida automático. API en Python (FastAPI), integraciones en n8n.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-automation-EA4B71?logo=n8n&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

## ¿Qué hace?

"Conéctame el formulario de mi web con mi Excel y que mande un email" es de las cosas que más se piden. **Lead Catcher** lo resuelve: una landing con formulario que envía los datos a una API en Python que los **valida**, y un workflow de n8n que los **guarda en Google Sheets** y dispara un **email de bienvenida** — sin escribir una línea de la API de Google ni de Gmail.

Punto clave de ingeniería: la API valida antes de reenviar, así a n8n solo llegan leads limpios. Y si n8n no está disponible, el lead se guarda en local en vez de perderse.

## Demo

<!-- Añade tu GIF: formulario enviado → fila en Sheets → email recibido. Ver docs/DEMO.md -->
![demo](docs/demo.gif)

## Tecnologías

| Capa | Herramienta |
|---|---|
| Frontend | HTML + CSS + JS (landing con formulario) |
| API | Python · FastAPI · Pydantic (validación) |
| Cliente HTTP | httpx |
| Integraciones | n8n (Webhook → Google Sheets → Gmail) |

## Instalación

```bash
git clone https://github.com/<tu-usuario>/lead-catcher.git
cd lead-catcher
pip install -r requirements.txt
cp .env.example .env   # pon tu N8N_WEBHOOK_URL (o déjala vacía para modo local)
```

> En Windows usa `copy` en lugar de `cp`.

## Uso

```bash
uvicorn src.api:app --reload
```

Abre **http://127.0.0.1:8000** y rellena el formulario.

- **Con `N8N_WEBHOOK_URL`**: el lead se reenvía a n8n → Google Sheets + email.
- **Sin ella**: el lead se guarda en `data/leads.jsonl` (ideal para probar sin n8n).

Probar la API directamente:

```bash
curl -X POST http://127.0.0.1:8000/lead \
  -H "Content-Type: application/json" \
  -d '{"name":"Ada","email":"ada@ejemplo.com","message":"Hola"}'
```

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/` | Sirve la landing con el formulario |
| `GET` | `/health` | Healthcheck (`{"status":"ok"}`) |
| `POST` | `/lead` | Recibe y valida un lead; reenvía a n8n o guarda local |

## Conectar con n8n

1. Importa `workflow.json` (`Workflows → Import from File`).
2. Copia la *Production URL* del nodo Webhook → `.env` (`N8N_WEBHOOK_URL`).
3. Configura credenciales de Google Sheets y Gmail en sus nodos.
4. Envía el formulario: la fila aparece en tu Sheet y llega el email.

```
Formulario → POST /lead (FastAPI valida) → Webhook n8n → Sheets → Gmail
```

Detalle en [`docs/arquitectura.md`](docs/arquitectura.md).

## Roadmap

- [x] Validación de leads con Pydantic
- [x] Reenvío a n8n + respaldo local
- [x] Landing con formulario
- [ ] Protección anti-spam (honeypot / rate limit)
- [ ] Doble opt-in (email de confirmación)
- [ ] Panel para ver los leads recogidos

## Licencia

MIT
