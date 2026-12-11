#!/bin/bash
# Executa os 3 experimentos de chaos e mede o RTO (docker compose local).
# Pré-requisito: docker compose -f docker-compose.technova.yml up -d --build --wait
cd "$(dirname "$0")/.." || exit 1
API=http://localhost:3000
NOTIF=http://localhost:3001
N=wt-technova-notifications-1
A=wt-technova-api-1
now() { date +%s.%N; }
elapsed() { awk "BEGIN{printf \"%.1f\", $2-$1}"; }
code() { curl -s -o /dev/null -m 2 -w '%{http_code}' "$1" 2>/dev/null; }
# wait_up URL LIMITE_S : imprime segundos até responder 200, ou TIMEOUT
wait_up() {
  local t0 limit=$2; t0=$(now)
  while [ "$(code "$1")" != "200" ]; do
    [ "$(awk "BEGIN{print ($(now)-$t0>$limit)}")" = "1" ] && { echo "TIMEOUT(${limit}s)"; return 1; }
    sleep 0.2
  done
  elapsed "$t0" "$(now)"
}

echo "##### Experimento 1 — Container Kill (hipótese: volta sozinho em < 30 s pela restart policy)"
echo "Restart policy: $(docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' $N)"
echo "Hora da falha: $(date +%H:%M:%S)"
docker kill $N >/dev/null
AUTO=$(wait_up $NOTIF/health 30); echo "Recuperação automática: $AUTO"
echo "Estado do container após 30 s: $(docker inspect -f '{{.State.Status}} (exit {{.State.ExitCode}})' $N)"
if [[ "$AUTO" == TIMEOUT* ]]; then
  T0=$(now); docker start $N >/dev/null
  MAN=$(wait_up $NOTIF/health 60); echo "RTO com intervenção manual (docker start): ${MAN}s"
fi

echo; echo "##### Experimento 2 — Degradação graceful (notifications parado)"
docker stop $N >/dev/null
echo "Resposta da API:"
curl -s -m 8 -w '\nHTTP=%{http_code}\n' -X POST $API/api/orders -H 'Content-Type: application/json' \
  -d '{"product":"Chaos Notebook","quantity":1,"customerEmail":"chaos@technova.com"}'
docker start $N >/dev/null; wait_up $NOTIF/health 60 >/dev/null

echo; echo "##### Experimento 3 — Full System Kill (hipótese: RTO < 60 s)"
echo "Hora do kill: $(date +%H:%M:%S)"
docker kill $A $N >/dev/null
AUTO3=$(wait_up $API/health 30); echo "Recuperação automática da API: $AUTO3"
if [[ "$AUTO3" == TIMEOUT* ]]; then
  T0=$(now)
  docker start $N >/dev/null
  RN=$(wait_up $NOTIF/health 60); TN=$(elapsed "$T0" "$(now)")
  docker start $A >/dev/null
  RA=$(wait_up $API/health 60); TT=$(elapsed "$T0" "$(now)")
  echo "Ordem manual: notifications primeiro (voltou em ${TN}s), depois api"
  echo "RTO total com intervenção manual (do primeiro docker start até os dois em 200): ${TT}s"
fi
echo "Hora do recovery completo: $(date +%H:%M:%S)"
