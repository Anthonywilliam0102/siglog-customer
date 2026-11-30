"""Converte o OpenAPI 3.1 gerado pelo FastAPI/Pydantic v2 em OpenAPI 3.0.3.

A esteira da disciplina valida `openapi.yaml` como OpenAPI 3.0.x; o 3.1 usa `type: "null"`, `const`, `examples` (lista)
e `exclusiveMinimum` numérico, que o 3.0 não aceita.
"""

from copy import deepcopy

REMOVER = {"contentEncoding", "contentMediaType"}


def _schema(node: dict) -> None:
    # anyOf/oneOf com null -> nullable
    for chave in ("anyOf", "oneOf"):
        if chave in node and isinstance(node[chave], list):
            sem_nulo = [i for i in node[chave] if i != {"type": "null"}]
            if len(sem_nulo) != len(node[chave]):
                node["nullable"] = True
                if len(sem_nulo) == 1:
                    del node[chave]
                    for k, v in sem_nulo[0].items():
                        node.setdefault(k, v)
                else:
                    node[chave] = sem_nulo
    # type: [..., "null"]
    if isinstance(node.get("type"), list):
        tipos = [t for t in node["type"] if t != "null"]
        if len(tipos) != len(node["type"]):
            node["nullable"] = True
        node["type"] = tipos[0] if len(tipos) == 1 else tipos[0] if tipos else "string"
    # const -> enum
    if "const" in node:
        node["enum"] = [node.pop("const")]
    # examples (lista) -> example
    if isinstance(node.get("examples"), list):
        exemplos = node.pop("examples")
        if exemplos:
            node.setdefault("example", exemplos[0])
    # exclusiveMinimum/Maximum numéricos -> booleanos
    for lim, ex in (("minimum", "exclusiveMinimum"), ("maximum", "exclusiveMaximum")):
        if isinstance(node.get(ex), (int, float)) and not isinstance(node.get(ex), bool):
            node[lim] = node.pop(ex)
            node[ex] = True
    for k in REMOVER:
        node.pop(k, None)


def _percorrer(valor) -> None:
    if isinstance(valor, dict):
        _schema(valor)
        for v in list(valor.values()):
            _percorrer(v)
    elif isinstance(valor, list):
        for v in valor:
            _percorrer(v)


def para_openapi_30(spec: dict) -> dict:
    novo = deepcopy(spec)
    novo["openapi"] = "3.0.3"
    _percorrer(novo)
    return novo
