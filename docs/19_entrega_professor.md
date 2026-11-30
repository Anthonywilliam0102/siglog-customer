# Entrega ao professor (repositório oficial da disciplina)

Repositório: https://github.com/marcolinoee/ads_universo_siglog · Regras: `CONTRIBUTING.md` do repositório da disciplina.
Nossa pasta: `squads/siglog-customer/`. **Um** integrante organiza branch e PR; os demais entregam o link e o `.pptx` no Google Classroom.

## Regras que a esteira cobra (conferidas aqui antes de enviar)
- Branch `feature/squad06-...` para `develop`; commits e título do PR no padrão `tipo(escopo): descrição` (ex.: `feat(siglog-customer): ...`).
- Descrição do PR preenchida com o template (marcar `[x]` Squad 06): texto pronto em `scripts/pr_professor.md`.
- `flake8 src/ --max-line-length=120`, `black --check src/` e `pytest --cov=src --cov-fail-under=75` (Python 3.11) dentro da pasta do squad.
- `openapi.yaml` em OpenAPI **3.0.x** (o FastAPI gera 3.1: convertemos em `src/api/openapi30.py`).
- Eventos no envelope corporativo (`eventType`, `version`, `eventId`, `occurredAt`, `producer`, `payload`); nenhum `.json` em `docs/` que não seja evento.
- Dockerfile com `USER` não-root; sem `.env` nem segredos; nada fora da pasta do squad.
- 1 revisão de um colega no PR (sem auto-aprovação).

## Passo a passo (na máquina de quem organiza o PR)
```bash
git pull                                   # no nosso repositório
sh scripts/entregar_ao_professor.sh        # clona o repositório da disciplina, monta a pasta, roda as checagens e cria o commit (sem enviar)
ENVIAR=1 sh scripts/entregar_ao_professor.sh   # idem, e faz o push da branch feature/squad06-entrega-modulo-customer
```
Depois: abrir o PR no link que o script imprime (base `develop`), colar `scripts/pr_professor.md`, pedir revisão a um colega e esperar os checks.
A montagem da pasta é automática (`scripts/montar_entrega.py`): reorganiza `docs/` no padrão `01_` a `11_` da disciplina e leva o código, os testes e o `.pptx`.

## Apresentação (Classroom)
`docs/apresentacao/SIGLOG_Squad06_Customer.pptx` (14 slides, para 15 minutos). Cada integrante anexa o **link da pasta ou do PR** e o **.pptx**.
