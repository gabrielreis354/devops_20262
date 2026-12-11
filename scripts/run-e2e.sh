#!/bin/bash
# Sobe os dois serviços, espera ficarem saudáveis e roda o E2E.
cd "$(dirname "$0")/.." || exit 1

echo "=== Iniciando serviços ==="
docker compose -f docker-compose.technova.yml up -d --build --wait || { docker compose -f docker-compose.technova.yml down; exit 1; }

echo "=== Verificando health checks ==="
curl -f http://localhost:3000/health || exit 1
curl -f http://localhost:3001/health || exit 1

echo "=== Rodando testes E2E ==="
( cd technova-notifications && \
  API_URL=http://localhost:3000 NOTIFICATIONS_URL=http://localhost:3001 \
  npx jest --config '{"testEnvironment":"node","rootDir":"."}' --runInBand tests/e2e/ )
EXIT_CODE=$?

echo "=== Parando serviços ==="
docker compose -f docker-compose.technova.yml down

exit $EXIT_CODE
