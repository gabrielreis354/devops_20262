# technova-notifications

Microserviço de notificações da TechNova (Node.js + Express). Recebe notificações dos pedidos e as registra em memória.

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/notifications/send` | Registra uma notificação (`orderId`, `customerEmail`, `type`, `message`) |
| GET | `/notifications` | Lista todas |
| GET | `/notifications/:orderId` | Lista as de um pedido |
| GET | `/health` | Health check |

```bash
npm ci && npm run lint && npm test   # qualidade
npm start                            # porta 3001
docker build -t technova-notifications:local .
```

## Pipeline

CI: `.github/workflows/notifications-ci.yml` (lint → test → build e push no Amazon ECR). CD: `notifications-cd.yml`.
