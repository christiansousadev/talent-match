from functools import lru_cache
from pathlib import Path
import re
from .extracao import normalizar


@lru_cache
def encoder():
    pasta = Path("/modelos/encoder")
    if not (pasta / "config.json").is_file():
        raise ValueError("Modelo ausente. Use o modo regras ou monte a pasta do encoder.")
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(str(pasta), local_files_only=True, device="cpu")


def similares(modelo, descricao, trechos):
    vetores = modelo.encode([descricao] + [t["texto"] for t in trechos], normalize_embeddings=True)
    notas = vetores[1:] @ vetores[0]
    return [dict(trechos[i], similaridade=round(float(notas[i]), 4))
            for i in notas.argsort()[::-1][:3] if notas[i] >= 0.33]


def avaliar(req, trechos, modelo=None):
    diretas, duvidas = [], []
    for trecho in trechos:
        frase = normalizar(trecho["texto"])
        def existe(termo):
            return bool(re.search(r"\b" + re.escape(normalizar(termo)) + r"\b", frase))
        grupos = [any(existe(t) for t in grupo) for grupo in req["grupos"]]
        if not any(grupos):
            continue
        intencao = any(existe(t) for t in ("nao","pretendo","estudar","desejo","nunca"))
        if all(grupos) and any(existe(a) for a in req["acoes"]) and not intencao:
            diretas.append(trecho)
        else:
            duvidas.append(trecho)
    semanticos = similares(modelo, req["descricao"], trechos) if modelo else []
    if diretas:
        status, motivo = "Direta", "Ação concluída e conceitos no mesmo trecho."
    elif duvidas or semanticos:
        status, motivo = "A confirmar", "Menção parcial, intenção, negação ou proximidade textual."
    else:
        status, motivo = "Sem menção", "Nenhum trecho correspondente nas seções lidas."
    return dict(requisito=req, status=status, motivo=motivo, fontes=diretas+duvidas, sugestoes=semanticos)
