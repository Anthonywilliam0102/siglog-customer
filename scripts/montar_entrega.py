"""Monta a pasta `squads/siglog-customer/` dentro de um clone do repositório oficial da disciplina.

Uso (na raiz do nosso repositório, depois de `git pull`):
    python scripts/montar_entrega.py <caminho-do-clone-do-repo-da-disciplina>

- Copia SOMENTE arquivos versionados no Git (nunca .env, node_modules, dist).
- Reorganiza a documentação no padrão da disciplina (docs/01_… a docs/11_…) e reescreve os links.
- Gera README.md e .env.example do squad. Não faz commit nem push.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SQUAD = "squads/siglog-customer"

# Documentos: nome atual -> nome na entrega (padrão da disciplina: 01 a 11 fixos; extras a partir do 12)
DOCS = {
    "01_product_vision.md": "01_product_vision.md",
    "02_requirements.md": "02_requirements.md",
    "04_ddd.md": "03_ddd.md",
    "05_context_map.md": "04_context_map.md",
    "07_api_contract.md": "05_api_contract.md",
    "08_events.md": "06_events.md",
    "06_architecture.md": "07_architecture.md",
    "11_security.md": "08_security.md",
    "10_observability.md": "09_observability.md",
    "13_load_test.md": "10_load_test.md",
    "12_atam.md": "11_atam.md",
    "03_personas.md": "12_personas.md",
    "09_database.md": "13_banco_de_dados.md",
    "16_ux_csd_empatia.md": "14_ux_csd_empatia.md",
    "20_integracao_squads.md": "15_integracao_squads.md",
    "21_seguranca.md": "16_rodada_de_seguranca.md",
    "14_demoday_roteiro.md": "17_roteiro_demoday.md",
    "18_publicacao.md": "18_publicacao.md",
    "15_supabase.md": "19_supabase.md",
    "validacao_local.md": "20_validacao_local.md",
}
# Caminhos copiados (relativos à raiz do nosso repositório)
COPIAR = [
    "src",
    "tests",
    "migrations",
    "scripts",
    "contracts",
    "monitoring",
    "frontend",
    "alembic.ini",
    "openapi.yaml",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.integracao.yml",
    "requirements.txt",
    "requirements-dev.txt",
    "pyproject.toml",
    ".flake8",
    "render.yaml",
]
IGNORAR = {"scripts/exportar_para_professor.sh", "scripts/montar_entrega.py"}


def arquivos_versionados() -> list[str]:
    saida = subprocess.check_output(["git", "ls-files"], cwd=RAIZ, text=True)
    return [f for f in saida.splitlines() if f]


def reescrever_links(texto: str) -> str:
    for antigo, novo in sorted(DOCS.items(), key=lambda kv: -len(kv[0])):
        texto = re.sub(rf"(?<![\w/]){re.escape(antigo)}", novo, texto)
        texto = texto.replace(f"docs/{antigo}", f"docs/{novo}")
    texto = texto.replace("docs/00_checklist.md", "docs/20_validacao_local.md")
    # arquivo só do repositório de origem (usa a tag YAML `!reset`, que o validador da disciplina não aceita)
    return texto.replace(
        "`docker-compose.supabase.yml`", "`docker-compose.supabase.yml` (somente no repositório de origem do squad)"
    )


def eventos_md() -> str:
    sys.path.insert(0, str(RAIZ))
    import json

    from src.domain import event_contracts as ec
    from src.domain.events import OFICIAIS, ROUTING_KEYS

    linhas = [
        "# 06 — Eventos de Domínio & Integração (`siglog-customer`)",
        "",
        "Consulte o catálogo oficial em [`corporate/event_catalog.md`](../../../corporate/event_catalog.md).",
        "Todos os eventos seguem o **envelope corporativo** (`eventType`, `version`, `eventId`, `occurredAt`, `producer`,"
        " `payload`), exchange `siglog.events` (topic, durável) e routing key `<modulo>.<evento_snake_case>`.",
        "Os contratos completos (JSON Schema e AsyncAPI) estão em `contracts/provided/` e são **gerados do código**"
        " (`scripts/gerar_contratos.py`); um teste automatizado garante que o código só publica eventos válidos.",
        "",
        "## Eventos Publicados por `siglog-customer`",
        "| Evento | Routing key | Origem | Consumidores previstos |",
        "| --- | --- | --- | --- |",
    ]
    consumidores = {
        "PedidoCriado": "`siglog-wms`, `siglog-finance`",
        "EntregaAvaliada": "`siglog-fleet`, `siglog-people`, `siglog-wms`",
        "CotacaoSolicitada": "`siglog-finance` (opcional)",
        "ChamadoAberto": "indicadores de SAC",
        "SinistroReclamado": "`siglog-finance` (estorno e indenização)",
        "ClienteNotificado": "auditoria",
    }
    for tipo, chave in ROUTING_KEYS.items():
        origem = "**oficial** (catálogo corporativo)" if tipo in OFICIAIS else "local do squad"
        linhas.append(f"| `{tipo}` | `{chave}` | {origem} | {consumidores[tipo]} |")
    linhas += [
        "",
        "> `SinistroReclamado` é a reclamação feita pelo cliente no portal. O evento oficial `SinistroRegistrado`"
        " pertence ao `siglog-track` (ocorrência em trânsito) e não é publicado por este módulo.",
        "",
        "## Eventos Consumidos por `siglog-customer`",
        "| Evento (oficial) | Produtor | Uso previsto no portal | Situação |",
        "| --- | --- | --- | --- |",
        "| `CargaRecebidaNoCD` | `siglog-wms` | Mostrar a carga como recebida no CD no pedido | **Pendente** (consumidor não implementado) |",
        "| `ViagemIniciada` | `siglog-fleet` | Atualizar o rastreamento para “em transporte” | **Pendente** |",
        "| `SensorTemperaturaAlerta` | `siglog-track` | Avisar o cliente e abrir chamado automático | **Pendente** |",
        "| `CTeEmitido` | `siglog-finance` | Mostrar documento fiscal e cobrança no pedido | **Pendente** |",
        "| `SinistroRegistrado` | `siglog-track` | Vincular a ocorrência ao pedido e ao SAC | **Pendente** |",
        "",
        "Hoje o portal já consulta **por API** (com URL e chave configuráveis na tela Integrações) o WMS, o Financeiro e o"
        " Rastreamento; os consumidores de eventos acima dependem do aceite dos contratos pelos outros squads.",
        "Regra de consumo: idempotência por `eventId` (`scripts/consumir_eventos.py` é a referência).",
        "",
        "## Exemplos de Payload (Contrato Corporativo)",
    ]
    for tipo in ROUTING_KEYS:
        linhas += [f"### `{tipo}`", "```json", json.dumps(ec.exemplo(tipo), ensure_ascii=False, indent=2), "```", ""]
    return "\n".join(linhas)


def readme() -> str:
    return """# Squad 06 — `siglog-customer` (CRM, SAC & Portal do Cliente)

Módulo integrante da plataforma **SIG-Log** (ADS 4º Período — Análise de Sistemas II / Universo).
Equipe **Student Help**: Anthony William, Edson Guilherme, Fellipe José e Juan Pablo.

## Sistema no ar (para avaliação)
| O quê | Endereço |
| --- | --- |
| Portal | https://siglog-customer.pages.dev |
| API (Swagger) | https://siglog-customer-api.onrender.com/docs |
| Repositório de origem do squad | https://github.com/Anthonywilliam0102/siglog-customer (release `v1.0.0`) |

> A API roda em plano gratuito que hiberna: o primeiro acesso pode levar cerca de 1 minuto.
> Entre com **Criar conta** (e-mail fictício, senha com 8 caracteres) ou **Entrar com GitHub**; contas novas são de cliente.

## Informações do Módulo
- **Bounded Context:** CRM, SAC & Portal do Cliente
- **Persistência Oficial:** PostgreSQL (container local; Supabase na versão publicada) — ver `docs/13_banco_de_dados.md` e `docs/adr/`
- **Porta Padrão (Dev):** `8006` (`APP_PORT`; dentro do container a API escuta em `8000`)
- **Eventos Publicados (oficiais):** `PedidoCriado`, `EntregaAvaliada`
- **Eventos locais:** `CotacaoSolicitada`, `ChamadoAberto`, `SinistroReclamado`, `ClienteNotificado`
- **Eventos Consumidos (previstos):** `CargaRecebidaNoCD`, `ViagemIniciada`, `SensorTemperaturaAlerta`, `CTeEmitido`,
  `SinistroRegistrado` — consumidores ainda **não implementados** (ver `docs/06_events.md`)
- **Stack:** Python 3.11, FastAPI, OpenAPI 3.0, RabbitMQ (Outbox), PostgreSQL, Docker, pytest (≥ 75%), Flake8/Black, Trivy,
  OpenTelemetry + Prometheus + Jaeger + Grafana e K6. Front em React + Vite (`frontend/`).

## Como executar
```bash
cp .env.example .env
docker compose up -d --build          # API em http://localhost:8006/docs, RabbitMQ, Prometheus, Grafana, Jaeger
```
| Serviço | Endereço |
| --- | --- |
| API (Swagger) | http://localhost:8006/docs |
| RabbitMQ (UI) | http://localhost:15672 |
| Grafana · Prometheus · Jaeger | http://localhost:3000 · http://localhost:9090 · http://localhost:16686 |

Testes e qualidade (dentro desta pasta):
```bash
pip install -r requirements.txt pytest pytest-cov flake8 black
black --check src/ && flake8 src/ --max-line-length=120
PYTHONPATH=. pytest --cov=src --cov-fail-under=75 tests/
```
Token de desenvolvimento para testar a API: `python scripts/gen_token.py <usuario> <cliente|atendente|gestor>`.
Portal em desenvolvimento: `cd frontend && cp .env.example .env.local && npm install && npm run dev`.

## Estrutura do Módulo
- `docs/` — documentação (`01_product_vision.md` a `11_atam.md` no padrão da disciplina; extras a partir de `12_`; ADRs em `adr/`)
- `src/` — código em camadas (`domain/`, `application/`, `infrastructure/`, `api/`)
- `tests/` — `unit/`, `integration/`, `contract/`, `security/`, `load/` (K6) e `e2e/` (Playwright, manual)
- `monitoring/` — Prometheus e dashboards Grafana
- `contracts/` — contratos que **entregamos** (`provided/`, gerado do código) e que **recebemos** dos outros squads (`consumed/`)
- `migrations/` — Alembic · `openapi.yaml` — contrato REST (gerado) · `frontend/` — portal

## Referências Corporativas
- [Catálogo de Eventos](../../corporate/event_catalog.md)
- [Context Map Corporativo](../../corporate/context_map.md)
- [Template de ADR](../../corporate/adr_template.md)
- [Guia de Contribuição](../../CONTRIBUTING.md)
"""


def env_example() -> str:
    original = (RAIZ / ".env.example").read_text(encoding="utf-8")
    cab = "# Variáveis de ambiente de exemplo — siglog-customer (Squad 06)\n# Copie para .env localmente (NUNCA versione o .env!)\n\n"
    return cab + original.replace("APP_PORT=8000", "APP_PORT=8006")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    clone = Path(sys.argv[1]).resolve()
    destino = clone / SQUAD
    if not (clone / "squads").is_dir():
        sys.exit(f"'{clone}' não parece o repositório da disciplina (falta a pasta squads/).")
    versionados = arquivos_versionados()

    # 1) código, testes, infraestrutura (somente arquivos versionados)
    copiados = 0
    for item in COPIAR:
        for f in versionados:
            if (f == item or f.startswith(item + "/")) and f not in IGNORAR:
                alvo = destino / f
                alvo.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(RAIZ / f, alvo)
                copiados += 1
    # 2) documentação no padrão da disciplina
    docs = destino / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    for antigo, novo in DOCS.items():
        origem = RAIZ / "docs" / antigo
        if novo == "06_events.md":
            (docs / novo).write_text(eventos_md(), encoding="utf-8")
        elif origem.is_file():
            (docs / novo).write_text(reescrever_links(origem.read_text(encoding="utf-8")), encoding="utf-8")
    adr = docs / "adr"
    shutil.rmtree(adr, ignore_errors=True)
    shutil.copytree(RAIZ / "docs" / "adr", adr)
    for md in adr.glob("*.md"):
        md.write_text(reescrever_links(md.read_text(encoding="utf-8")), encoding="utf-8")
    # 2b) apresentação do Demoday (editável) junto da documentação
    pptx = RAIZ / "docs" / "apresentacao" / "SIGLOG_Squad06_Customer.pptx"
    if pptx.is_file():
        shutil.copy2(pptx, docs / "21_apresentacao_demoday.pptx")
    # 3) README e .env.example do squad
    (destino / "README.md").write_text(readme(), encoding="utf-8")
    (destino / ".env.example").write_text(env_example(), encoding="utf-8")
    # 4) limpeza dos .gitkeep que viraram desnecessários
    for gk in destino.rglob(".gitkeep"):
        if any(p.name != ".gitkeep" for p in gk.parent.iterdir()):
            gk.unlink()
    print(f"OK: {copiados} arquivos copiados + documentação para {destino}")


if __name__ == "__main__":
    main()
