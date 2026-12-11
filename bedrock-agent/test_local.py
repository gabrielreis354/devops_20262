"""Teste local das 3 Lambdas (sem AWS)."""
import importlib.util
import json
import pathlib

BASE = pathlib.Path(__file__).parent / "lambdas"


def load(name):
    spec = importlib.util.spec_from_file_location(f"handler_{name}", BASE / name / "handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_event(action_group, api_path, params):
    return {
        "actionGroup": action_group,
        "apiPath": api_path,
        "httpMethod": "POST",
        "requestBody": {"content": {"application/json": {
            "properties": [{"name": k, "value": v} for k, v in params.items()]}}}
    }


def call(name, action_group, api_path, params):
    result = load(name).lambda_handler(make_event(action_group, api_path, params), None)
    assert result["messageVersion"] == "1.0"
    assert result["response"]["httpStatusCode"] == 200
    assert result["response"]["apiPath"] == api_path
    return json.loads(result["response"]["responseBody"]["application/json"]["body"])


print("=== Teste: Analyze PR (diff ruim) ===")
body = call("analyze_pr", "pr-analyzer", "/analyze-pr", {
    "prNumber": "1", "repoName": "test/repo",
    "diff": 'password = "admin123"\nFROM node:latest', "prTitle": "update stuff"})
print(f"  Findings: {len(body['findings'])} | Risco: {body['riskLevel']} | Recomendacao: {body['recommendation']}")
for f in body["findings"]:
    print(f"    [{f['severity']}] {f['message']}")
assert body["riskLevel"] == "high" and body["recommendation"] == "request_changes"
assert any("senha" in f["message"] for f in body["findings"])
assert any("conventional" in f["message"] for f in body["findings"])

print("=== Teste: Analyze PR (diff bom) ===")
body = call("analyze_pr", "pr-analyzer", "/analyze-pr", {
    "diff": "FROM node:18-alpine\nUSER appuser\nHEALTHCHECK CMD true", "prTitle": "feat(api): adiciona rota"})
print(f"  Findings: {len(body['findings'])} | Risco: {body['riskLevel']} | Recomendacao: {body['recommendation']}")
assert body["findings"] == [] and body["recommendation"] == "approve"

print("=== Teste: Detect Drift ===")
body = call("detect_drift", "drift-detector", "/detect-drift", {
    "terraformDir": "terraform/notifications", "environment": "staging"})
print(f"  hasDrift: {body['hasDrift']} | recursos: {len(body['driftedResources'])}")
assert body["hasDrift"] is True and body["driftedResources"][0]["resourceType"] == "aws_security_group"

print("=== Teste: Generate Runbook ===")
body = call("generate_runbook", "runbook-generator", "/generate-runbook", {
    "scenario": "OOM Kill", "severity": "high", "affectedServices": "technova-notifications, technova-api"})
print(f"  {body['title']} | passos: {len(body['steps'])}")
assert len(body["steps"]) == 4 and "technova-notifications" in body["steps"][0]["command"]

print("Testes locais OK")
