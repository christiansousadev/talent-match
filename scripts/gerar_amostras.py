from pathlib import Path
from docx import Document
from PIL import Image, ImageDraw
from reportlab.pdfgen.canvas import Canvas

BASE = Path("dados/exemplo")
BASE.mkdir(parents=True, exist_ok=True)
CVS = {
    "CV-A": ["Integrei APIs REST com Python.", "Escrevi consultas SQL.", "Pretendo estudar Docker."],
    "CV-B": ["Conhecimentos em Python e APIs REST.", "Implantei aplicações com Docker."],
    "CV-C": ["Escrevi consultas SQL para o financeiro.", "Ainda não implantei aplicações com Docker."],
}
for codigo, frases in CVS.items():
    linhas = ["Experiência", "Analista de sistemas | 2024–2025", *frases, "Formação", "Sistemas • Faculdade Exemplo"]
    (BASE / (codigo + ".txt")).write_text("\n".join(linhas), encoding="utf-8")
    if codigo == "CV-B":
        doc = Document()
        doc.core_properties.author = "Laboratório local"
        for linha in linhas:
            if linha == frases[-1]:
                doc.add_table(rows=1, cols=1).cell(0,0).text = linha
            else:
                doc.add_paragraph(linha)
        doc.save(BASE / "CV-B.docx")
    else:
        pdf = Canvas(str(BASE / (codigo + ".pdf")), invariant=1)
        for i, linha in enumerate(linhas):
            pdf.drawString(60, 760 - 30*i, linha)
        pdf.save()

imagem = Image.new("RGB", (640, 400), "white")
ImageDraw.Draw(imagem).text((45, 100), "Documento ficticio digitalizado", fill="black")
imagem.save(BASE / "somente-imagem.pdf", "PDF")
