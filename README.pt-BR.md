# TalentMatch

[![Read in English](docs/readme-en.svg)](README.md)

Rastreie um requisito da vaga até uma frase do currículo. O TalentMatch indica a página, o parágrafo ou a célula de tabela de cada evidência e permite registrar perguntas para a entrevista. A análise mede a cobertura do documento. A decisão de contratação fica com a pessoa responsável pela revisão.

![Matriz no Streamlit com os três currículos, os requisitos R1 a R3 e o trecho selecionado](docs/tela.png)

## Executar a demonstração local

Use Docker Desktop com contêineres Linux e Compose v2. Execute os comandos no PowerShell na raiz do repositório. O primeiro build baixa os pacotes. As regras padrão funcionam em CPU com as amostras em português incluídas no projeto.

~~~powershell
docker compose build api
docker compose up -d --wait
docker compose exec -T api python -m scripts.demo --modo regras
docker compose exec -T api python -m pytest -q
~~~

Abra a [tela de revisão](http://127.0.0.1:8521) ou a [documentação interativa da API](http://127.0.0.1:8121/docs). Todos os nomes e documentos da demonstração são fictícios.

## Conferir uma menção ao Docker

1. Escolha **CV-A.pdf** em **Currículo e método** e depois **R3** em **Requisito**. A frase “Pretendo estudar Docker” descreve uma intenção e recebe o rótulo **A confirmar**.
2. Escolha **Pergunta aberta**, digite “Em que contexto você já utilizou Docker?” e clique em **Registrar revisão**. Recarregue a página e confira se a nota continua ao lado do trecho original.
3. Compare o mesmo requisito em **CV-B.docx**. A tabela registra uma implantação realizada. O PDF digitalizado `somente-imagem.pdf` segue para **Leitura manual** porque a extração não recuperou trechos utilizáveis.

![Seleção do requisito, leitura da fonte e revisão da evidência](docs/demo.gif)

### Resultados esperados no modo de regras

| Arquivo | R1 · REST + Python | R2 · SQL | R3 · Docker |
|---|---|---|---|
| CV-A.pdf | Direta | Direta | A confirmar |
| CV-B.docx | A confirmar | Sem menção | Direta |
| CV-C.pdf | Sem menção | Direta | A confirmar |

O [gabarito](dados/exemplo/gabarito.json) reúne quatro ocorrências de **Direta**, três de **A confirmar** e duas de **Sem menção**. A ausência de uma menção se refere apenas às seções lidas. Vocabulário, títulos e falhas de extração podem afetar a cobertura.

## Como as evidências são registradas

- **`POST /documentos`** · Envie PDF ou DOCX de até 5 MB no campo multipart `arquivo`. A [extração](talent_match/extracao.py) lê PDFs sem senha de até 20 páginas com pypdf ou percorre parágrafos e tabelas do DOCX com python-docx. Coloque títulos como `Experiência`, `Formação`, `Projetos` e `Conhecimentos` em linhas próprias. O filtro de contatos é heurístico. Use apenas dados fictícios.
- **`POST /analises`** · Informe o hash em `documento` e escolha `regras` em `modo`. O spaCy separa as frases. A [busca](talent_match/busca.py) exige todos os [grupos de termos e um verbo de ação](dados/exemplo/vaga.json) na mesma frase e descarta a evidência direta se houver termos de negação ou intenção configurados.
- **`GET /analises/{chave}`** · Consulte as evidências e envie uma decisão e uma nota de 3 a 1.000 caracteres em `POST /analises/{chave}/revisoes`. Cada nota registra data e autoria simulada. O PostgreSQL identifica análises por documento, vaga, método e revisão. Repetir a importação preserva o histórico. O Alembic aplica as migrações na inicialização.

## Busca semântica opcional

Coloque um snapshot completo de um modelo multilíngue Sentence Transformers em `modelos/encoder/`, por exemplo `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Confira a licença e substitua o marcador abaixo pela revisão dos pesos baixados para identificar os resultados correspondentes.

~~~powershell
$env:SEMANTICO = '1'
$env:REVISAO_MODELO = 'substitua-pela-revisao-do-snapshot'
docker compose build api
docker compose up -d --wait
docker compose exec -T api python -m scripts.demo --modo semantico
~~~

O encoder roda localmente na CPU e sugere até três trechos por requisito com similaridade de cosseno ≥ 0,33. Apenas as regras concedem evidência direta. Calibre esse limite ilustrativo com exemplos independentes antes de interpretar o resultado.

## Validação e encerramento

Os [testes](tests/test_talent.py) verificam importações, persistência da revisão, arquivos inválidos e fila manual em um esquema temporário do PostgreSQL. Vetores controlados verificam a ordenação por similaridade. A qualidade do encoder depende do modelo instalado. Consulte as [amostras e transcrições](dados/exemplo) e o [gerador](scripts/gerar_amostras.py), que usa ReportLab, Pillow e python-docx. Execute `docker compose down` para interromper os serviços preservando o volume do banco.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
