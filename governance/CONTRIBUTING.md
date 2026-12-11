# Como contribuir

## Fluxo
1. Crie uma branch a partir da `main` (`feat/...`, `fix/...`, `docs/...`).
2. Faça commits no padrão **Conventional Commits** (`feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`, `ci`).
3. Abra um Pull Request usando o template. O CI (lint, testes, build) e o workflow *Conventional Commits* precisam passar.
4. O PR precisa de revisão do(s) dono(s) do `CODEOWNERS` antes do merge na `main`.

## Regras
- Nunca commitar segredos, `.env`, `*.tfstate` ou `node_modules`.
- Deploy sempre passa por staging antes de produção, com health check.
- Terraform no Learner Lab: usar `LabRole`/`LabInstanceProfile`, região `us-east-1`, e `terraform destroy` ao final.

## Branch protection (configuração no GitHub)
Settings → Branches → regra para `main`:
- exigir Pull Request e ao menos 1 aprovação;
- exigir os checks de status (CI e Conventional Commits);
- exigir revisão de CODEOWNERS;
- bloquear push direto e force push.
