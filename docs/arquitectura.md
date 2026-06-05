# Arquitectura

```
   Navegador (landing)            Tu servidor                     n8n (cloud o self-hosted)
   ┌────────────────┐   POST /lead   ┌─────────────────┐  webhook   ┌──────────────────────┐
   │  index.html    │ ─────────────▶ │  FastAPI (api)  │ ─────────▶ │ Webhook → Set →       │
   │  formulario    │   JSON         │  valida datos   │   JSON     │ Google Sheets → Gmail │
   └────────────────┘                └────────┬────────┘            └──────────────────────┘
                                              │ (si n8n no responde)
                                              ▼
                                     data/leads.jsonl (respaldo local)
```

## Por qué esta separación

- **FastAPI valida antes de reenviar.** El navegador puede mandar basura; la API
  comprueba que el email tenga formato válido y el nombre no esté vacío (Pydantic).
  A n8n solo llegan leads limpios.
- **Respaldo local.** Si `N8N_WEBHOOK_URL` no está configurada o n8n no responde,
  el lead se guarda en `data/leads.jsonl` en vez de perderse. Esto también permite
  probar el servicio sin tener n8n montado.
- **n8n hace las integraciones.** Guardar en Google Sheets y mandar el email de
  bienvenida son dos nodos de n8n — sin escribir código de la API de Google ni de Gmail.

## Gotcha de n8n

Los datos que envía la API llegan al Webhook bajo `{{ $json.body }}` (no en la raíz).
Por eso el nodo *Normalizar campos* lee `$json.body.name`, `$json.body.email`, etc.
