"""Analise automatizada de Pull Requests."""
import json
import re


def lambda_handler(event, context):
    """Analisa o diff de um PR buscando problemas."""
    parameters = extract_parameters(event)
    diff = parameters.get("diff", "")
    pr_title = parameters.get("prTitle", "")

    findings = []

    # Seguranca: credenciais hardcoded e CIDR aberto
    security_patterns = [
        (r'password\s*=\s*["\'].+["\']', "Possivel senha hardcoded"),
        (r'(api_key|secret|token)\s*=\s*["\'].+["\']', "Possivel secret hardcoded"),
        (r"0\.0\.0\.0/0", "CIDR aberto: acesso irrestrito"),
    ]
    for pattern, message in security_patterns:
        if re.search(pattern, diff, re.IGNORECASE):
            findings.append({
                "type": "security",
                "severity": "error",
                "message": message,
                "suggestion": "Use variaveis de ambiente ou AWS Secrets Manager"
            })

    # Docker: boas praticas
    if "Dockerfile" in diff or "FROM " in diff:
        if "USER" not in diff:
            findings.append({
                "type": "security",
                "severity": "warning",
                "message": "Dockerfile sem USER: rodara como root",
                "suggestion": "Adicionar USER non-root"
            })
        if "HEALTHCHECK" not in diff:
            findings.append({
                "type": "improvement",
                "severity": "warning",
                "message": "Dockerfile sem HEALTHCHECK",
                "suggestion": "Adicionar instrucao HEALTHCHECK"
            })
        if re.search(r"FROM\s+\S+:latest", diff):
            findings.append({
                "type": "improvement",
                "severity": "warning",
                "message": "Imagem base com tag latest",
                "suggestion": "Fixar a versao da imagem (ex.: node:18-alpine)"
            })

    # Conventional commits no titulo
    valid_prefixes = "feat|fix|docs|style|refactor|test|chore|ci"
    if pr_title and not re.match(rf"^({valid_prefixes})(\(.+\))?: .+", pr_title):
        findings.append({
            "type": "style",
            "severity": "info",
            "message": f'Titulo nao segue conventional commits: "{pr_title}"',
            "suggestion": "Formato: tipo(escopo): descricao"
        })

    risk_level = "high" if any(f["severity"] == "error" for f in findings) else "low"
    recommendation = "request_changes" if risk_level == "high" else "approve"

    result = {
        "summary": f"{len(findings)} finding(s). Risco: {risk_level}",
        "riskLevel": risk_level,
        "findings": findings,
        "recommendation": recommendation
    }
    return format_response(event, result)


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

