# TalentMatch

Uma ferramenta para **conferir competências pelo documento de origem**. Selecione uma candidatura, leia os trechos e deixe perguntas para a próxima conversa. O recrutador controla a análise humana. A aplicação não classifica candidatos.

![Matriz com os requisitos da vaga de integrações](docs/tela.png)

## Reproduzir a avaliação local

Use Docker Desktop com Compose v2 em uma máquina com Docker para Linux. No PowerShell, abra a pasta deste repositório. O primeiro build baixa imagens e pacotes. A busca por regras funciona com CPU e dados locais, sem contas de IA.

~~~powershell
docker compose build api
docker compose up -d --wait
docker compose exec -T api python -m scripts.demo --modo regras
docker compose exec -T api python -m pytest -q
~~~

Abra **http://localhost:8521**. A documentação da API está em http://localhost:8121/docs. Escolha CV-A, depois R3. Leia “Pretendo estudar Docker”, registre “Em que contexto você já utilizou Docker?” e confirme a nota após recarregar. O arquivo somente-imagem.pdf aparece na fila manual.

| Documento | APIs REST + Python | Consultas SQL | Implantação com Docker |
|---|---|---|---|
| CV-A.pdf | Direta | Direta | A confirmar |
| CV-B.docx | A confirmar | Sem menção | Direta |
| CV-C.pdf | Sem menção | Direta | A confirmar |

O gabarito tem quatro evidências diretas, três menções a confirmar e duas ausências. “Ainda não implantei” exige conferência. “Sem menção” descreve apenas a cobertura do documento. Uma tecnologia pode ter sinônimos e a experiência relevante pode estar fora das seções reconhecidas.

![Demonstração da revisão de um requisito](docs/demo.gif)

## Como funciona

1. `POST /documentos` recebe o campo multipart `arquivo`. Pypdf lê até 20 páginas ou python-docx percorre parágrafos e células. Limite de 5 MB. Use os títulos Experiência, Formação, Projetos ou Conhecimentos em linhas próprias. As regras de contato são heurísticas. Use currículos sintéticos.
2. `POST /analises` recebe `documento` (hash) e `modo`. O spaCy divide o texto em frases. Para o modo regras, os verbos e os grupos obrigatórios constam em [vaga.json](dados/exemplo/vaga.json). Uma afirmação elegível requer todos os grupos, verbo de ação e ausência de intenção ou negação identificada.
3. `GET /analises/{id}` permite revisar o resultado. A rota `POST /analises/{id}/revisoes` adiciona nota, requisito, data e identidade simulada, preservando as evidências. O Streamlit usa esses mesmos caminhos.
4. PostgreSQL armazena documentos, análises e revisões. A chave incorpora vaga, hash, método e revisão. A migração Alembic é automática. Os testes HTTP usam um esquema PostgreSQL temporário revertido ao fim.

## Busca semântica opcional

Coloque em `modelos/encoder/` um snapshot completo de um modelo multilíngue Sentence Transformers, por exemplo `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Consulte a licença do modelo escolhido e registre o identificador da revisão baixada. A imagem padrão é menor e funciona só com regras. Para produzir a imagem CPU com o encoder, execute no PowerShell:

~~~powershell
$env:SEMANTICO = '1'
$env:REVISAO_MODELO = 'substitua-pela-revisao-do-snapshot'
docker compose build api
docker compose up -d --wait
docker compose exec -T api python -m scripts.demo --modo semantico
~~~

São exibidas até três sugestões por requisito acima de 0,33 de similaridade de cosseno. Esse limite ilustrativo requer calibração em dados independentes. A recuperação semântica não concede evidência direta. O teste com vetores controlados confere a ordenação. O modelo real depende do snapshot instalado pelo visitante.

As amostras prontas e transcrições estão em [dados/exemplo](dados/exemplo). O [gerador](scripts/gerar_amostras.py) usa ReportLab, Pillow e python-docx. Para encerrar, execute `docker compose down`. O volume preserva as revisões.
