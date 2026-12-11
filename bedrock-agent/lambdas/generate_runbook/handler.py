"""Geracao automatica de runbooks."""
import json
from datetime import datetime, timezone


def lambda_handler(event, context):
    """Gera um runbook a partir de um cenario de incidente."""
    parameters = extract_parameters(event)
    scenario = parameters.get("scenario", "")
    severity = parameters.get("severity", "medium")
    services = parameters.get("affectedServices", "technova-notifications")

    if isinstance(services, str):
        services = [s.strip() for s in services.split(",")]
    service = services[0] if services else "technova-notifications"

    runbook = {
        "title": f"Runbook: {scenario}",
        "severity": severity,
        "estimatedTime": "5-15 minutos",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "steps": [
            {"order": 1, "action": "Verificar status do servico",
             "command": f"docker ps -a --filter name={service}",
             "expectedResult": "Identificar o estado atual do container", "rollback": "N/A"},
            {"order": 2, "action": "Verificar logs recentes",
             "command": f"docker logs --tail 50 {service}",
             "expectedResult": "Identificar a causa raiz", "rollback": "N/A"},
            {"order": 3, "action": "Reiniciar servico",
             "command": f"docker restart {service}",
             "expectedResult": "Container em estado Running", "rollback": f"docker stop {service}"},
            {"order": 4, "action": "Validar health check",
             "command": "curl -f http://localhost:3001/health",
             "expectedResult": "HTTP 200 com status healthy",
             "rollback": "Escalar para a equipe de infra"}
        ],
        "prevention": [
            "Configurar alertas de memoria (threshold 80%)",
            "Implementar graceful shutdown",
            "Adicionar health check com intervalo mais curto",
            "Documentar no postmortem"
        ]
    }
    return format_response(event, runbook)


def extract_parameters(event):
    props = event.get("requestBody", {}).get("content", {}).get(
        "application/json", {}).get("properties", [])
    return {p["name"]: p["value"] for p in props}


def format_response(event, result):
    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup": event.get("actionGroup", ""),
            "apiPath": event.get("apiPath", ""),
            "httpMethod": "POST",
            "httpStatusCode": 200,
            "responseBody": {
                "application/json": {
                    "body": json.dumps(result, ensure_ascii=False)
                }
            }
        }
    }

