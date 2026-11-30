#!/bin/sh
# Entrega do squad no repositório oficial da disciplina (fluxo GitFlow do CONTRIBUTING.md).
# Uso (na raiz do nosso repositório, com `git pull` feito e o ambiente Python com `pip install -r requirements-dev.txt`):
#   sh scripts/entregar_ao_professor.sh            # prepara tudo e PARA antes do push (revise o que foi preparado)
#   ENVIAR=1 sh scripts/entregar_ao_professor.sh   # além disso, faz o push da branch (precisa de acesso ao repositório)
# Nunca faz push em main/develop: só na branch feature/squad06-entrega-modulo-customer.
set -eu
# Sempre clonamos o repositório do professor. Sem permissão de escrita nele? Faça um fork no GitHub e passe FORK_URL=<url-do-seu-fork>.git:
# a branch é enviada ao fork e o PR é aberto do fork para o develop do professor.
REPO_URL="https://github.com/marcolinoee/ads_universo_siglog.git"
FORK_URL="${FORK_URL:-}"
PASTA="${PASTA_PROFESSOR:-../ads_universo_siglog}"
BRANCH="feature/squad06-entrega-modulo-customer"
MSG="feat(siglog-customer): entrega do módulo CRM, SAC e Portal do Cliente"

AQUI="$(pwd)"
[ -d "$PASTA/.git" ] || git clone "$REPO_URL" "$PASTA"
PASTA="$(cd "$PASTA" && pwd)"   # caminho absoluto (o script troca de pasta várias vezes)
cd "$PASTA"
git fetch origin
git checkout develop
git pull --ff-only origin develop
if git rev-parse --verify "$BRANCH" >/dev/null 2>&1; then
  echo "ERRO: a branch $BRANCH já existe neste clone. Apague-a (git branch -D $BRANCH) ou use outro clone."; exit 1
fi
git checkout -b "$BRANCH"
cd "$AQUI"
python scripts/montar_entrega.py "$PASTA"
cd "$PASTA/squads/siglog-customer"
echo "== Black / Flake8 / Pytest (mesmos passos da esteira)"
black --check src/
flake8 src/ --max-line-length=120
PYTHONPATH=. pytest --cov=src --cov-fail-under=75 tests/ -q -p no:cacheprovider
cd "$PASTA"
PADRAO="sb_secret_[A-Za-z0-9_]{10,}|eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,}\.|sk_[A-Za-z0-9_-]{30,}|ghp_[A-Za-z0-9]{20,}"
if grep -rIlE "$PADRAO" squads/siglog-customer >/dev/null 2>&1; then echo "ABORTADO: possível segredo na pasta do squad"; grep -rIlE "$PADRAO" squads/siglog-customer; exit 2; fi
git add squads/siglog-customer
OUTROS="$(git status --short | grep -v 'squads/siglog-customer' || true)"
[ -z "$OUTROS" ] || { echo "ABORTADO: há alterações fora da pasta do squad:"; echo "$OUTROS"; exit 3; }
git commit -m "$MSG"
echo "== Commit criado em $BRANCH:"; git log --oneline -1; git show --stat --oneline HEAD | tail -3
if [ "${ENVIAR:-0}" = "1" ]; then
  ALVO="${FORK_URL:-origin}"
  git push -u "$ALVO" "$BRANCH"
  if [ -n "$FORK_URL" ]; then
    DONO="$(echo "$FORK_URL" | sed -E 's#.*github.com[:/]([^/]+)/.*#\1#')"
    echo "== Enviado ao fork. Abra o PR (base: develop do repositório da disciplina):"
    echo "https://github.com/marcolinoee/ads_universo_siglog/compare/develop...$DONO:$BRANCH?expand=1"
  else
    echo "== Enviado. Abra o PR (base: develop):"
    echo "https://github.com/marcolinoee/ads_universo_siglog/compare/develop...$BRANCH?expand=1"
  fi
  echo "Título: $MSG   |  Descrição: copie scripts/pr_professor.md (marque [x] Squad 06)"
else
  echo "== Pronto para enviar. Revise e rode de novo com ENVIAR=1 (com fork: FORK_URL=<url-do-fork>.git ENVIAR=1 ...)"
fi
