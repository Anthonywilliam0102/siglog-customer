"""Envelope corporativo e catálogo de eventos publicados.

Ver docs/06_events.md e corporate/event_catalog.md (repositório da disciplina).

Envelope obrigatório (6 chaves): eventType, version, eventId, occurredAt, producer, payload.
Routing key: <modulo>.<evento_snake_case> no exchange `siglog.events` (topic, durável).
"""

import uuid
from datetime import datetime, timezone

PRODUCER = "siglog-customer"
VERSION = "1.0"

ROUTING_KEYS = {
    "CotacaoSolicitada": "customer.cotacao_solicitada",
    "PedidoCriado": "customer.pedido_criado",  # oficial (catálogo corporativo, evento 1)
    "ChamadoAberto": "customer.chamado_aberto",
    "SinistroReclamado": "customer.sinistro_reclamado",  # local; `SinistroRegistrado` é do siglog-track
    "EntregaAvaliada": "customer.entrega_avaliada",  # oficial (catálogo corporativo, evento 10)
    "ClienteNotificado": "customer.cliente_notificado",
}
OFICIAIS = {"PedidoCriado", "EntregaAvaliada"}


def envelope(event_type: str, payload: dict) -> dict:
    return {
        "eventType": event_type,
        "version": VERSION,
        "eventId": str(uuid.uuid4()),
        "occurredAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "producer": PRODUCER,
        "payload": payload,
    }
