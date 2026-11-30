## Squad Responsável
- [ ] Squad 01 — `siglog-wms` (WMS & Estoque/CD)
- [ ] Squad 02 — `siglog-fleet` (Frota, Modais & Roteirização)
- [ ] Squad 03 — `siglog-track` (Rastreamento & Telemetria IoT)
- [ ] Squad 04 — `siglog-finance` (Financeiro & Faturamento)
- [ ] Squad 05 — `siglog-people` (RH, Jornada & Escalonamento)
- [x] Squad 06 — `siglog-customer` (CRM, SAC & Portal do Cliente)
- [ ] Camada Corporativa / Governança (`corporate/` ou `.github/`)

## Marco / Encontro
- **Marco / Encontro:** Marco 2 — Implementação & CI/CD · entrega final para o Demoday (30/11/2026)

## Descrição do Problema
Entrega consolidada do módulo `siglog-customer` (CRM, SAC & Portal do Cliente) no repositório oficial: documentação completa
(`docs/01` a `docs/11` no padrão da disciplina, mais extras e ADRs), código-fonte em camadas, testes, Dockerfile/Compose,
monitoramento e contratos de integração. Sem issue vinculada (entrega única do squad).

## Solução Aplicada
- **API FastAPI** (UC01–UC10): clientes, cotações, pedidos (RN07), rastreamento, SAC com SLA, sinistros e avaliações (RN02: cliente só vê o que é dele).
- **Eventos no envelope corporativo** (`eventType`, `version`, `eventId`, `occurredAt`, `producer`, `payload`) via Outbox + worker no exchange
  `siglog.events`. Oficiais publicados: `PedidoCriado` e `EntregaAvaliada` (payload do catálogo). Locais: `CotacaoSolicitada`, `ChamadoAberto`,
  `SinistroReclamado`, `ClienteNotificado`. Contratos gerados do código em `contracts/provided/` (JSON Schema + AsyncAPI).
- **OpenAPI 3.0.3** (`openapi.yaml`) servido e validado; contratos propostos para WMS, Financeiro e Tracking em `contracts/consumed/`.
- **Portal React** publicado (https://siglog-customer.pages.dev) com API no Render e PostgreSQL/login no Supabase; integrações por API com chave por squad.
- **Observabilidade e qualidade:** logs JSON, `/metrics`, traces OpenTelemetry (Jaeger), dashboard Grafana, K6, ATAM, rodada de segurança (`tests/security/`).
- **Persistência:** PostgreSQL com Alembic (ADR-002). Estrutura em `squads/siglog-customer/` conforme o guia (docs/, src/, tests/, monitoring/).

## Testes e Evidências
- `pytest --cov=src --cov-fail-under=75 tests/` com Python 3.11: **140 testes passando, cobertura 95%**.
- `flake8 src/ --max-line-length=120` e `black --check src/`: sem erros.
- `openapi.yaml` validado como OpenAPI 3.0.3; 6 exemplos de evento validados contra o envelope corporativo.
- Dockerfile com usuário não-root (`USER app`); imagem verificada com Trivy na esteira do repositório de origem.
- K6 local: 100 req/s com p95 de 415 ms e 0,19% de erro; acima disso a API recusa rápido (503). Detalhes em `docs/10_load_test.md`.
- Sistema no ar e verificado: release `v1.0.0` em https://github.com/Anthonywilliam0102/siglog-customer.

## Riscos e Impactos de Integração
- Nenhuma alteração fora de `squads/siglog-customer/`. Sem mudança no catálogo corporativo nem em contratos de outros squads.
- Consumidores dos eventos `CargaRecebidaNoCD`, `ViagemIniciada`, `SensorTemperaturaAlerta`, `CTeEmitido` e `SinistroRegistrado` estão **previstos e ainda não
  implementados** (dependem do aceite dos contratos pelos outros squads); hoje o portal consulta WMS, Financeiro e Tracking por API configurável.
- `tipoCarga` (padrão `SECA`) e `slaHoras` (72) em `PedidoCriado` são valores padrão: o portal ainda não coleta esses dados.
- Variáveis de ambiente apenas em `.env.example` (sem segredos). Rollback: remover a pasta do squad.

---

## Checklist — Definition of Done Corporativa (DOD-01 a DOD-12)
- [x] **DOD-01 (Critérios de Aceitação):** Todos os cenários Gherkin da User Story / Issue vinculada foram atendidos.
- [x] **DOD-02 (Testes & Cobertura):** Testes unitários/integração/contrato implementados e passando (`pytest` com cobertura ≥ 75%, quando houver código).
- [x] **DOD-03 (Contrato OpenAPI):** Especificação OpenAPI 3.0 atualizada e válida (quando houver alteração de API).
- [x] **DOD-04 (Contrato de Eventos):** Eventos JSON seguem o envelope corporativo e catálogo em `corporate/event_catalog.md`.
- [x] **DOD-05 (Observabilidade):** Logs estruturados (JSON), métricas Prometheus (`/metrics`) e traces OpenTelemetry configurados (quando aplicável).
- [x] **DOD-06 (Resiliência & Erros):** Tratamento de erros padronizado, validação de entrada (Pydantic) e idempotência no consumo de mensagens.
- [x] **DOD-07 (GitFlow):** Branch `feature/squad06-entrega-modulo-customer` → `develop`.
- [x] **DOD-08 (Commits Semânticos):** Título do PR e commits seguem Conventional Commits.
- [ ] **DOD-09 (Code Review):** Revisão solicitada e aprovada por pelo menos **1 colega** da equipe (sem auto-aprovação).
- [x] **DOD-10 (Padronização de Código):** `flake8 --max-line-length=120` e `black --check` aprovados sem erros.
- [x] **DOD-11 (Container & Segurança):** `Dockerfile` não roda como `root`, Trivy sem falhas `CRITICAL` e pipeline CI verde.
- [x] **DOD-12 (Documentação & Zero Segredos):** `README.md` / `docs/` / `.env.example` atualizados e nenhum arquivo `.env` ou segredo foi versionado.
