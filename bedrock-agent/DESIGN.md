# DevOps Agent — Design Document

## Visão Geral
Agente que apoia o ciclo DevOps da TechNova via AWS Bedrock: revisa PRs, detecta drift e gera runbooks.

## Arquitetura

```
GitHub Event → GitHub Actions → Bedrock Agent → Action Groups (Lambda) → Resposta
                                      ↕
                              Knowledge Base (S3 + Embeddings)
```

## Action Groups

| Nome | Lambda | Trigger | Output |
|------|--------|---------|--------|
| PR Analyzer | analyze_pr | PR opened/updated | Comentário no PR |
| Drift Detector | detect_drift | Schedule / PR com label infra | Report no PR |
| Runbook Generator | generate_runbook | Issue com label runbook-needed | Commit no repo |

## Knowledge Base
- **Fonte:** S3 com `knowledge-base/` (padrões de arquitetura, histórico de incidentes, políticas de deploy)
- **Embedding:** Amazon Titan Text Embeddings v2
- **Vector Store:** OpenSearch Serverless

## Modelo
- **Foundation Model:** Claude 3 Haiku (rápido e econômico para code review)
- **Fallback:** análise por regras locais (as próprias Lambdas) se o Bedrock estiver indisponível

## Permissões (Learner Lab)
- **Resource role:** `LabRole` — sem criar IAM

## Decisões de Design
1. Lambdas separadas por action group (responsabilidade única).
2. Fallback local para não bloquear pipelines se a AWS falhar.
3. Diffs maiores que 50 KB são truncados, para respeitar o limite de contexto.
4. Conventional commits verificados no título do PR.

## Status e limites desta entrega
- **Implementado e testado localmente:** as 3 Lambdas, o schema OpenAPI e o `test_local.py` (`python test_local.py`).
- **Não implantado:** o agente no Bedrock, a knowledge base e o OpenSearch. Em testes anteriores no Learner Lab, listar e invocar modelos do Bedrock retornou *AccessDenied*, e OpenSearch Serverless tem custo fora do free tier. Por isso o workflow tem o fallback local e a implantação ficou como próximo passo.
- **`detect_drift`:** hoje devolve um drift simulado; em produção executaria `terraform plan -detailed-exitcode`.
