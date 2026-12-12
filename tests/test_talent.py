import json
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient
from api.main import app
from api.repositorio import Base, Sessao, engine
from scripts.demo import carregar
from talent_match.busca import similares


def test_integracao():
    # Uma transação externa isola todos os commits HTTP e volta ao estado original.
    with engine.connect() as conn:
        tr = conn.begin()
        conn.exec_driver_sql("CREATE SCHEMA teste_talent")
        conn.exec_driver_sql("SET LOCAL search_path TO teste_talent")
        Base.metadata.create_all(conn)
        Sessao.configure(bind=conn, join_transaction_mode="create_savepoint")
        try:
            c = TestClient(app)
            carregar(c,"regras")
            a = c.get("/analises").json()["analises"][0]
            url = f"/analises/{a['id']}/revisoes"
            assert c.post(url, json={"requisito":"R3","decisao":"Pergunta aberta","texto":"Usou em produção?"}).status_code == 200
            carregar(c,"regras")
            dados = c.get("/analises").json()
            assert len(dados["analises"]) == 3
            assert dados["manual"] == ["somente-imagem.pdf"]
            assert len(dados["analises"][0]["revisoes"]) == 1
            for doc in dados["analises"]:
                esperado = json.loads(Path("dados/exemplo/gabarito.json").read_text())[doc["nome"]]
                assert [e["status"] for e in doc["evidencias"]] == esperado
            assert "Tabela" in dados["analises"][1]["evidencias"][2]["fontes"][0]["origem"]
            assert c.post("/documentos", files={"arquivo":("ruim.pdf",b"")}).status_code == 422
        finally:
            Sessao.configure(bind=engine)
            tr.rollback()


def test_vetores():
    class Modelo:
        def encode(self, textos, normalize_embeddings):
            return np.array([[1.,0.],[0.,1.],[1.,0.]])
    assert similares(Modelo(),"API",[{"texto":"Outra"},{"texto":"Serviços"}])[0]["texto"] == "Serviços"
