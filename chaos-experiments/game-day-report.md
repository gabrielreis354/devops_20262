# Game Day Report — TechNova

## Informações Gerais
- **Data:** 10/12/2026 (experimentos entre 21:23 e 21:30)
- **Participante:** Gabriel Reis Cunha — RA 6325149
- **Ambiente:** Docker local (`docker-compose.technova.yml`), Docker 29 no WSL2
- **Serviços testados:** technova-api (:3000), technova-notifications (:3001), ambos com `restart: unless-stopped` e healthcheck
- **Como reproduzir:** `docker compose -f docker-compose.technova.yml up -d --build --wait && bash chaos-experiments/run-chaos.sh` (saída bruta em `resultado-bruto.txt`)

## Resumo Executivo

| Hipótese | Resultado | RTO Medido | Meta |
|----------|-----------|------------|------|
| H1: Container Recovery (docker kill) | ❌ Refutada: não voltou sozinho | Sem recuperação automática em 30 s (e ainda parado 4 min depois). Com `docker start` manual: 0,6 s | < 30 s |
| H2: Degradação Graceful | ✅ Confirmada | N/A (a API não falhou) | API não falha |
| H3: Full System Recovery | ❌ Refutada: nada voltou sozinho | Sem recuperação automática em 30 s. Com `docker start` manual: 4,1 s | < 60 s |

## Detalhes dos Experimentos

### H1 — Container Kill Recovery
- Restart policy: `unless-stopped`. Falha às 21:28:49 (`docker kill` no notifications).
- **Resultado:** o container ficou `exited (137)` e não foi reiniciado. Numa primeira execução, ele continuou parado por mais de 4 minutos (kill às 21:23:30, ainda `Exited` às 21:28).
- **Interpretação:** nesta versão do Docker, `docker kill` é tratado como parada manual, e a restart policy só age quando o processo morre por conta própria (crash). Ou seja, a hipótese estava certa para *crash* e errada para *kill manual*. O experimento mediu o cenário errado, e isso é uma lição por si só.
- RTO com intervenção humana: 0,6 s (`docker start`). O RTO real em produção depende de alguém (ou algo) agir.

### H2 — Degradação Graceful
- Com o notifications parado, `POST /api/orders` respondeu **HTTP 201** com `{"id":4,"product":"Chaos Notebook","quantity":1,"status":"pending","notificationSent":false}`.
- O pedido foi criado e a notificação ficou marcada como não enviada (`notificationSent: false`), sem erro 500.
- Resiliência implementada: `try/catch` com timeout de 2 s na chamada HTTP. Pattern: *graceful degradation* (circuit breaker simplificado, sem estado).

### H3 — Full System Recovery
- Kill dos dois serviços às 21:29:30. Nenhum voltou sozinho (mesma causa do H1).
- Com intervenção manual: notifications voltou em 1,8 s e a API depois; **RTO total de 4,1 s** do primeiro `docker start` até os dois responderem 200.
- Ordem correta de recuperação: notifications primeiro, depois a API. A API tolera a ausência do notifications (H2), então a ordem não é obrigatória, mas a notificação só é enviada se o serviço já estiver no ar.

## Melhorias Identificadas

1. [ ] **Recuperação sem humano:** usar um orquestrador (ECS ou Kubernetes), que recria o container quando o healthcheck falha. O Docker puro não age sobre o estado *unhealthy*.
2. [ ] **Medir também o cenário de crash real** (processo morrendo sozinho), que a restart policy cobre. Para isso, rodar o Node com `init: true` (tini) permite matar o processo sem derrubar o PID 1.
3. [ ] Medir o **RTO desde a detecção** (alarme) e separar TTD de TTR.
4. [ ] Adicionar alarme sobre `/health` e *runbook* ligado a ele.

## Lições Aprendidas

- **Hipótese refutada também é resultado.** O valor do chaos engineering é descobrir, em ambiente controlado, que a premissa "a restart policy me protege" só vale para parte dos cenários.
- **RTO meta ≠ RTO medido.** A meta (30 s e 60 s) não foi atingida *sem intervenção*. O RTO medido de 0,6 s e 4,1 s só vale se houver quem execute o `docker start`.
- Degradação graceful funcionou porque foi pensada no código (`try/catch` + timeout), não por causa da infraestrutura.
- O *blast radius* era local e controlado, sem impacto fora do experimento.
