from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Literal
import json
import os

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.dialects.postgresql import insert

from talent_match.extracao import extrair
from talent_match.busca import avaliar, encoder
from .repositorio import Analise, Documento, Revisao, Sessao

app = FastAPI(title="TalentMatch")
VAGA = json.loads(Path("dados/exemplo/vaga.json").read_text(encoding="utf-8"))


class Pedido(BaseModel):
    documento: str
    modo: Literal["regras", "semantico"] = "regras"


class Nota(BaseModel):
    requisito: str
    decisao: Literal["Pergunta aberta", "Conferida", "Reaberta"]
    texto: str = Field(min_length=3, max_length=1000)


@app.post("/documentos")
def importar(arquivo: UploadFile):
    nome = Path(arquivo.filename or "").name
    extensao = Path(nome).suffix.lower()
    dados = arquivo.file.read(5000001)
    if not 0 < len(dados) <= 5000000 or extensao not in {".pdf",".docx"}:
        raise HTTPException(422, "Envie um PDF ou DOCX de até 5 MB.")
    chave = sha256(dados).hexdigest()
    try:
        trechos = extrair(dados, extensao)
    except Exception as erro:
        raise HTTPException(422, "Documento ilegível. Confira o formato, a senha e o limite de 20 páginas de PDF.") from erro
    with Sessao.begin() as db:
        db.execute(insert(Documento).values(id=chave, nome=nome, trechos=trechos).on_conflict_do_nothing())
    return {"id":chave, "manual":not trechos, "trechos":trechos}


@app.post("/analises")
def analisar(p: Pedido):
    versao = os.getenv("REVISAO_MODELO", "local-1") if p.modo == "semantico" else "1"
    chave = sha256((p.documento + json.dumps(VAGA) + p.modo + versao).encode()).hexdigest()
    with Sessao.begin() as db:
        documento = db.get(Documento, p.documento)
        if not documento:
            raise HTTPException(404, "Documento ausente.")
        if documento.trechos and not db.get(Analise, chave):
            try:
                modelo = encoder() if p.modo == "semantico" else None
                evidencias = [avaliar(r, documento.trechos, modelo) for r in VAGA["requisitos"]]
            except (ImportError, ValueError, OSError, RuntimeError) as erro:
                raise HTTPException(503, "Confira os pesos e as dependências do encoder ou escolha regras.") from erro
            db.execute(insert(Analise).values(id=chave, documento=p.documento, vaga=VAGA,
                       modo=p.modo + "/" + versao, evidencias=evidencias).on_conflict_do_nothing())
        return {"id":chave if documento.trechos else None, "manual":not documento.trechos}


def detalhe(db, a):
    doc = db.get(Documento, a.documento)
    notas = db.query(Revisao).filter_by(analise=a.id).order_by(Revisao.id)
    return dict(id=a.id, nome=doc.nome, modo=a.modo, vaga=a.vaga, evidencias=a.evidencias,
                trechos=doc.trechos, revisoes=[r.dados for r in notas])


@app.get("/analises")
def listar():
    with Sessao() as db:
        return {"analises":[detalhe(db, a) for a in db.query(Analise).join(Documento).order_by(Documento.nome)],
                "manual":[d.nome for d in db.query(Documento) if not d.trechos]}


@app.get("/analises/{chave}")
def obter(chave: str):
    with Sessao() as db:
        a = db.get(Analise, chave)
        if not a:
            raise HTTPException(404)
        return detalhe(db, a)


@app.post("/analises/{chave}/revisoes")
def revisar(chave: str, nota: Nota):
    with Sessao.begin() as db:
        a = db.get(Analise, chave)
        if not a:
            raise HTTPException(404)
        if nota.requisito not in {r["id"] for r in a.vaga["requisitos"]} or len(nota.texto.strip()) < 3:
            raise HTTPException(422, "Confira o requisito e a justificativa.")
        dados = dict(**nota.model_dump(), autor="Alice · RH", instante=datetime.now(timezone.utc).isoformat())
        db.add(Revisao(analise=chave, dados=dados))
    return dados
