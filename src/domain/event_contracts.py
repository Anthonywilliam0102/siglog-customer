"""Contratos (JSON Schema) dos eventos que ESTE squad publica. Fonte única: `scripts/gerar_contratos.py` gera
`contracts/provided/` a partir daqui, e os testes garantem que o código só publica eventos válidos.
"""

from src.domain.events import PRODUCER, ROUTING_KEYS, VERSION

UUID = {"type": "string", "format": "uuid"}
DECIMAL = {
    "type": "string",
    "pattern": r"^\d+(\.\d+)?$",
    "description": 'valor monetário como texto decimal (ex.: "290.40")',
}


def _obj(props: dict, required: list[str] | None = None) -> dict:
    return {"type": "object", "properties": props, "required": required or list(props), "additionalProperties": False}


NULL_UUID = {"type": ["string", "null"], "format": "uuid"}

DATA = {
    "CotacaoSolicitada": _obj(
        {
            "cotacaoId": UUID,
            "clienteId": UUID,
            "origem": {"type": "string"},
            "destino": {"type": "string"},
            "pesoKg": {"type": "number"},
            "volumeM3": {"type": "number"},
        }
    ),
    "PedidoCriado": _obj(
        {
            "pedidoId": UUID,
            "clienteId": UUID,
            "origem": {"type": "string"},
            "destino": {"type": "string"},
            "itens": {
                "type": "array",
                "items": _obj(
                    {"sku": {"type": "string"}, "quantidade": {"type": "integer"}, "pesoKg": {"type": "number"}}
                ),
            },
            "tipoCarga": {"enum": ["SECA", "REFRIGERADA", "PERIGOSA"]},
            "slaHoras": {"type": "integer"},
            "cotacaoId": UUID,
            "volumeM3": {"type": "number"},
            "valorEstimadoBRL": DECIMAL,
        }
    ),
    "ChamadoAberto": _obj(
        {
            "ticketId": UUID,
            "clienteId": UUID,
            "pedidoId": NULL_UUID,
            "categoria": {"type": "string"},
            "prioridade": {"enum": ["ALTA", "MEDIA", "BAIXA"]},
        }
    ),
    "SinistroReclamado": _obj(
        {
            "sinistroId": UUID,
            "pedidoId": UUID,
            "clienteId": UUID,
            "tipoSinistro": {"type": "string"},
            "valorReclamadoBRL": DECIMAL,
        }
    ),
    "EntregaAvaliada": _obj(
        {
            "avaliacaoId": UUID,
            "pedidoId": UUID,
            "viagemId": {"type": ["string", "null"]},
            "nota": {"type": "integer", "minimum": 1, "maximum": 5},
            "comentario": {"type": ["string", "null"]},
            "entregueNoPrazo": {"type": ["boolean", "null"]},
            "clienteId": UUID,
        }
    ),
    "ClienteNotificado": _obj({"clienteId": UUID, "canal": {"type": "string"}, "motivo": {"type": "string"}}),
}

DESCRICAO = {
    "CotacaoSolicitada": "Evento local: cliente pediu uma cotação. Consumidor típico: Financeiro (opcional).",
    "PedidoCriado": "Evento OFICIAL (catálogo corporativo, nº 1). Pedido criado a partir de uma cotação válida. "
    "Consumidores: WMS (iniciar separação) e Financeiro (frete e cobrança).",
    "ChamadoAberto": "Evento local: chamado de atendimento aberto no SAC (indicadores).",
    "SinistroReclamado": "Evento local: cliente registrou reclamação de avaria ou extravio. "
    "Consumidor: Financeiro (estorno e indenização). "
    "Não confundir com `SinistroRegistrado` (oficial, produtor siglog-track).",
    "EntregaAvaliada": "Evento OFICIAL (catálogo corporativo, nº 10). Cliente avaliou a entrega. "
    "Consumidores: Frota, People e WMS. `viagemId` e `entregueNoPrazo` ficam nulos até a integração com Frota/Track.",
    "ClienteNotificado": "Evento local: notificação enviada ao cliente (auditoria).",
}

_CLI = "b2852258-1c3d-4e5f-8a9b-0c1d2e3f4a5b"
_PED = "6d2331ec-0a1b-4c2d-8e3f-4a5b6c7d8e9f"
EXEMPLOS_DATA = {
    "CotacaoSolicitada": {
        "cotacaoId": "3f6c8f0e-6b1d-4c2a-9a55-1a2b3c4d5e61",
        "clienteId": _CLI,
        "origem": "São Paulo/SP",
        "destino": "Recife/PE",
        "pesoKg": 120.5,
        "volumeM3": 1.2,
    },
    "PedidoCriado": {
        "pedidoId": _PED,
        "clienteId": _CLI,
        "origem": "São Paulo/SP",
        "destino": "Recife/PE",
        "itens": [{"sku": "CARGA-GERAL", "quantidade": 1, "pesoKg": 120.5}],
        "tipoCarga": "SECA",
        "slaHoras": 72,
        "cotacaoId": "3f6c8f0e-6b1d-4c2a-9a55-1a2b3c4d5e61",
        "volumeM3": 1.2,
        "valorEstimadoBRL": "290.40",
    },
    "ChamadoAberto": {
        "ticketId": "5a4a428f-9b8c-4d7e-a6f5-1e2d3c4b5a69",
        "clienteId": _CLI,
        "pedidoId": _PED,
        "categoria": "ATRASO",
        "prioridade": "ALTA",
    },
    "SinistroReclamado": {
        "sinistroId": "7b8c9d0e-1f2a-4b3c-8d4e-5f6a7b8c9d0e",
        "pedidoId": _PED,
        "clienteId": _CLI,
        "tipoSinistro": "AVARIA",
        "valorReclamadoBRL": "180.00",
    },
    "EntregaAvaliada": {
        "avaliacaoId": "1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f",
        "pedidoId": _PED,
        "viagemId": None,
        "nota": 5,
        "comentario": "Tudo certo",
        "entregueNoPrazo": None,
        "clienteId": _CLI,
    },
    "ClienteNotificado": {"clienteId": _CLI, "canal": "email", "motivo": "pedido EM_TRANSPORTE"},
}


def envelope_schema(event_type: str) -> dict:
    """Schema completo da mensagem (envelope corporativo + `payload`) de um evento."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"https://siglog.local/contracts/customer/{event_type}.schema.json",
        "title": event_type,
        "description": DESCRICAO[event_type],
        "type": "object",
        "required": ["eventType", "version", "eventId", "occurredAt", "producer", "payload"],
        "additionalProperties": False,
        "properties": {
            "eventType": {"const": event_type},
            "version": {"const": VERSION},
            "eventId": {
                **UUID,
                "description": "UUID v4 único. Consumidores devem deduplicar por este campo (entrega at-least-once).",
            },
            "occurredAt": {
                "type": "string",
                "format": "date-time",
                "description": "UTC, ISO-8601 (ex.: 2026-10-15T14:30:00Z)",
            },
            "producer": {"const": PRODUCER},
            "payload": DATA[event_type],
        },
    }


def exemplo(event_type: str) -> dict:
    return {
        "eventType": event_type,
        "version": VERSION,
        "eventId": "0b1c2d3e-4f5a-4b6c-8d7e-9f0a1b2c3d4e",
        "occurredAt": "2026-11-27T12:00:00Z",
        "producer": PRODUCER,
        "payload": EXEMPLOS_DATA[event_type],
    }


def asyncapi() -> dict:
    canais = {}
    for tipo, chave in ROUTING_KEYS.items():
        canais[chave] = {
            "description": DESCRICAO[tipo],
            "subscribe": {
                "operationId": f"consumir{tipo}",
                "message": {"name": tipo, "contentType": "application/json", "payload": envelope_schema(tipo)},
            },
        }
    return {
        "asyncapi": "2.6.0",
        "info": {
            "title": "SIG-Log Customer — eventos publicados",
            "version": "1.0.0",
            "description": "Exchange topic `siglog.events` (durável). "
            "Entrega at-least-once via Outbox: deduplique por `eventId`.",
        },
        "servers": {
            "broker": {
                "url": "${RABBITMQ_URL}",
                "protocol": "amqp",
                "description": "RabbitMQ compartilhado entre os squads",
            }
        },
        "channels": canais,
    }
