import os
from sqlalchemy import JSON, Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

engine = create_engine(os.environ["DATABASE_URL"])
Sessao = sessionmaker(engine)
Base = declarative_base()


class Documento(Base):
    __tablename__ = "documentos"
    id = Column(String, primary_key=True)
    nome = Column(String)
    trechos = Column(JSON)


class Analise(Base):
    __tablename__ = "analises"
    id = Column(String, primary_key=True)
    documento = Column(String, ForeignKey("documentos.id"))
    vaga = Column(JSON)
    modo = Column(String)
    evidencias = Column(JSON)


class Revisao(Base):
    __tablename__ = "revisoes"
    id = Column(Integer, primary_key=True)
    analise = Column(String, ForeignKey("analises.id"))
    dados = Column(JSON)
