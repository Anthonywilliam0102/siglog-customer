"""Garante que a API expõe os endpoints do Anexo A.6 do Project Kit."""

from fastapi.testclient import TestClient

from src.api.main import app

ESPERADOS = {
    ("post", "/customers"),
    ("post", "/quotes"),
    ("post", "/orders"),
    ("get", "/orders/{order_id}"),
    ("get", "/orders/{order_id}/tracking"),
    ("post", "/tickets"),
    ("post", "/claims"),
    ("post", "/feedback"),
}


def test_endpoints_do_anexo_a6_presentes():
    spec = TestClient(app).get("/openapi.json").json()
    presentes = {(met, path) for path, ops in spec["paths"].items() for met in ops}
    assert ESPERADOS <= presentes


def test_eventos_publicados_tem_routing_key():
    from src.domain.events import ROUTING_KEYS

    assert set(ROUTING_KEYS) == {
        "CotacaoSolicitada",
        "PedidoCriado",
        "ChamadoAberto",
        "SinistroReclamado",
        "EntregaAvaliada",
        "ClienteNotificado",
    }


def test_contrato_servido_em_openapi_30():
    """A esteira da disciplina exige OpenAPI 3.0.x (o FastAPI gera 3.1 por padrão)."""
    import json

    spec = TestClient(app).get("/openapi.json").json()
    assert spec["openapi"].startswith("3.0")
    texto = json.dumps(spec)
    assert '"type": "null"' not in texto and '"const"' not in texto
    assert TestClient(app).get("/docs").status_code == 200  # Swagger continua funcionando
