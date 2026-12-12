# TalentMatch

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Trace a job requirement back to a sentence in a résumé. TalentMatch links each finding to a page, paragraph or table cell and gives the recruiter a place to record follow-up questions. The system evaluates document coverage. Hiring decisions stay with the reviewer.

![Streamlit matrix of the three résumés against requirements R1 to R3, with the selected source text](docs/tela.png)

## Run the local demo

Use Docker Desktop with Linux containers and Compose v2. Run these commands in PowerShell from the repository root. The first build downloads packages. The default rules engine runs on CPU with the included Portuguese samples.

~~~powershell
docker compose build api
docker compose up -d --wait
docker compose exec -T api python -m scripts.demo --modo regras
docker compose exec -T api python -m pytest -q
~~~

Open the [review screen](http://127.0.0.1:8521) or the [interactive API docs](http://127.0.0.1:8121/docs). All names and documents in the demo are fictional.

## Review a Docker claim

1. Select **CV-A.pdf** under **Currículo e método**, then choose **R3** under **Requisito**. The source reads “Pretendo estudar Docker” (I intend to study Docker). This is a plan, so the rule labels it **A confirmar**.
2. Choose **Pergunta aberta**, enter “Em que contexto você já utilizou Docker?” and click **Registrar revisão**. Reload the page and check that the note remains beside the original text.
3. Compare **CV-B.docx** for the same requirement. Its table contains a completed deployment. The image-only file `somente-imagem.pdf` goes to **Leitura manual** because no usable passages were extracted.

![Selecting a requirement, reading its source and reviewing the finding](docs/demo.gif)

### Expected results in rules mode

| File | R1 · REST + Python | R2 · SQL | R3 · Docker |
|---|---|---|---|
| CV-A.pdf | Direta | Direta | A confirmar |
| CV-B.docx | A confirmar | Sem menção | Direta |
| CV-C.pdf | Sem menção | Direta | A confirmar |

The [expected matrix](dados/exemplo/gabarito.json) contains four direct matches (**Direta**), three findings to verify (**A confirmar**) and two missing mentions (**Sem menção**). A missing mention only describes the sections read. Vocabulary, headers and incomplete extraction can affect coverage.

## How the evidence is stored

- **`POST /documentos`** · Upload a PDF or DOCX as multipart field `arquivo`, up to 5 MB. [Extraction](talent_match/extracao.py) reads up to 20 unencrypted PDF pages with pypdf or traverses DOCX paragraphs and tables with python-docx. Give Portuguese headings such as `Experiência`, `Formação`, `Projetos` and `Conhecimentos` their own lines. Contact filtering is heuristic. Use synthetic files only.
- **`POST /analises`** · Pass the document hash as `documento` and set `modo` to `regras`. spaCy splits passages into sentences. The [matcher](talent_match/busca.py) checks for all [required term groups and an action verb](dados/exemplo/vaga.json) in the same sentence and rejects direct matches containing configured negation or intent terms.
- **`GET /analises/{chave}`** · Read the evidence, then append a decision and a 3–1,000 character note with `POST /analises/{chave}/revisoes`. Each note has a timestamp and a simulated reviewer. PostgreSQL stores analyses by document, job definition, method and revision. Rerunning the same import preserves the review history. Alembic applies schema migrations on startup.

## Optional semantic search

Place a complete multilingual Sentence Transformers snapshot in `modelos/encoder/`, for example `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Check its license. Replace the placeholder below with the downloaded revision so cached analyses reflect the weights you used.

~~~powershell
$env:SEMANTICO = '1'
$env:REVISAO_MODELO = 'substitua-pela-revisao-do-snapshot'
docker compose build api
docker compose up -d --wait
docker compose exec -T api python -m scripts.demo --modo semantico
~~~

The encoder runs locally on CPU and suggests up to three passages per requirement with cosine similarity ≥ 0.33. Only the rules can grant a direct match. Calibrate this illustrative threshold with independent examples before interpreting it.

## Validation and shutdown

The [tests](tests/test_talent.py) exercise imports, review persistence, invalid uploads and the manual queue in a temporary PostgreSQL schema. A controlled vector test covers similarity ordering. Real encoder quality depends on the installed model. Browse the [samples and transcripts](dados/exemplo) or inspect the [fixture generator](scripts/gerar_amostras.py), which uses ReportLab, Pillow and python-docx. Run `docker compose down` to stop the services and retain the database volume.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
