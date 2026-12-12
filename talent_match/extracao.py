from io import BytesIO
import unicodedata
import re

from docx import Document
from docx.table import Table
from pypdf import PdfReader
import spacy

segmentador = spacy.blank("pt")
segmentador.add_pipe("sentencizer")


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.casefold()) if not unicodedata.combining(c))


def percorrer(conteudo, extensao):
    if extensao == ".pdf":
        pdf = PdfReader(BytesIO(conteudo))
        if pdf.is_encrypted or len(pdf.pages) > 20:
            raise ValueError("Use até 20 páginas sem senha.")
        for pagina, dados in enumerate(pdf.pages, 1):
            for n, linha in enumerate((dados.extract_text() or "").splitlines(), 1):
                yield f"Página {pagina} · linha {n}", linha
    else:
        doc = Document(BytesIO(conteudo))
        for n, bloco in enumerate(doc.iter_inner_content(), 1):
            if isinstance(bloco, Table):
                for linha, row in enumerate(bloco.rows, 1):
                    for coluna, celula in enumerate(row.cells, 1):
                        yield f"Tabela {n} · célula {linha},{coluna}", celula.text
            else:
                yield f"Parágrafo {n}", bloco.text


def extrair(conteudo, extensao):
    secao = None
    trechos = []
    secoes = {"experiencia", "experiencia profissional", "projetos", "formacao", "formacao academica", "conhecimentos"}
    for origem, bloco in percorrer(conteudo, extensao):
        for linha in bloco.strip().splitlines():
            titulo = normalizar(linha.strip().rstrip(":"))
            if titulo in secoes:
                secao = linha.strip()
                continue
            if titulo in {"dados pessoais", "contato", "referencias", "informacoes pessoais"}:
                secao = None
            if not secao or "@" in linha or re.search(r"\d{4,5}-\d{4}", linha):
                continue
            for frase in segmentador(linha).sents:
                trechos.append(dict(secao=secao, origem=origem, texto=frase.text.strip()))
    return trechos
