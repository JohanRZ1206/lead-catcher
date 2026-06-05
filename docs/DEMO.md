# Cómo probar y grabar la demo

## Levantar el servicio en local

```bash
pip install -r requirements.txt
uvicorn src.api:app --reload
```

Abre http://127.0.0.1:8000 → verás la landing con el formulario.

Sin `N8N_WEBHOOK_URL` configurada, los leads se guardan en `data/leads.jsonl`
(modo de prueba). Rellena el formulario y revisa que aparezca una línea nueva
en ese archivo.

## Probar la API directamente

```bash
curl -X POST http://127.0.0.1:8000/lead \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Ada\",\"email\":\"ada@ejemplo.com\",\"message\":\"Hola\"}"
```

## Conectar con n8n (modo real)

1. Importa `workflow.json` en n8n.
2. Copia la *Production URL* del nodo Webhook y ponla en `.env` como `N8N_WEBHOOK_URL`.
3. Configura tus credenciales de Google Sheets y Gmail en sus nodos.
4. Rellena el formulario → la fila aparece en tu Sheet y llega el email de bienvenida.

## Grabar el GIF

Plano ideal (cierra el círculo en 10 segundos):
1. Relleno el formulario en la landing.
2. Aparece la fila en Google Sheets.
3. Llega el email de bienvenida.

Guarda el GIF como `docs/demo.gif` y enlázalo en el README.
