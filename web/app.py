import os
import httpx
import streamlit as st

st.set_page_config(page_title="TalentMatch", layout="wide")
api = httpx.Client(base_url=os.environ["API_URL"], timeout=120)
st.caption("TALENTMATCH   /   RECRUTAMENTO")
st.title("Evidências por requisito")
st.write("V-01 · Integrações  •  Confira as fontes antes de registrar uma decisão.")
with st.expander("Importar currículo"):
    arquivo = st.file_uploader("Documento com seções de experiência e formação", type=["pdf","docx"])
    modo = st.radio("Busca", ["regras", "semantico"], horizontal=True)
    if st.button("Analisar", disabled=not arquivo):
        doc = api.post("/documentos", files={"arquivo":(arquivo.name,arquivo.getvalue())})
        if doc.is_success:
            r = api.post("/analises",json={"documento":doc.json()["id"], "modo":modo})
            if not r.is_success:
                st.error(r.json()["detail"])
            else:
                st.success("Importação registrada.")
        else:
            st.error(doc.json()["detail"])
dados = api.get("/analises").raise_for_status().json()
if dados["manual"]:
    st.warning("Leitura manual · " + ", ".join(dados["manual"]))
analises = dados["analises"]
if not analises:
    st.info("Envie um arquivo ou carregue os documentos de exemplo conforme o README.")
    st.stop()
opcoes = {a["nome"]+" · "+a["modo"]+" · "+a["id"][:6]:a for a in analises}
matriz = [{"Arquivo":nome, **{e["requisito"]["id"]:e["status"] for e in a["evidencias"]}} for nome,a in opcoes.items()]
st.dataframe(matriz, hide_index=True, width="stretch")
esquerda, direita = st.columns([1,1.2], gap="large")
with esquerda:
    a = opcoes[st.selectbox("Currículo e método", list(opcoes))]
    pendentes = st.checkbox("Apenas pendências")
    notas = {n["requisito"]:n["decisao"] for n in a["revisoes"]}
    op = {e["requisito"]["id"]+" · "+e["requisito"]["descricao"]:e for e in a["evidencias"]
          if not pendentes or notas.get(e["requisito"]["id"], e["status"]) not in ("Direta","Conferida")}
    if not op:
        st.success("Todas as evidências foram conferidas.")
        st.stop()
    item = op[st.selectbox("Requisito", list(op))]
    rid = item["requisito"]["id"]
    st.subheader(item["status"])
    st.caption(item["motivo"])
    for fonte in item["fontes"] + item["sugestoes"]:
        with st.container(border=True):
            st.write(fonte["texto"])
            st.caption(fonte["origem"] + " · " + fonte["secao"])
            if "similaridade" in fonte:
                st.caption(f"Busca semântica · {fonte['similaridade']}")
    with st.expander("Todos os trechos lidos"):
        for trecho in a["trechos"]:
            st.text(trecho["texto"])
with direita:
    with st.form(a["id"]+rid, clear_on_submit=True):
        st.subheader("Revisão de " + rid)
        decisao = st.radio("Decisão",["Pergunta aberta","Conferida","Reaberta"],horizontal=True)
        texto = st.text_area("Justificativa ou pergunta",max_chars=1000)
        if st.form_submit_button("Registrar revisão",type="primary"):
            r = api.post(f"/analises/{a['id']}/revisoes",json={"requisito":rid,"decisao":decisao,"texto":texto})
            if r.is_success:
                st.rerun()
            st.error("Inclua uma justificativa.")
    for n in reversed(a["revisoes"]):
        if n["requisito"] == rid:
            st.caption(n["autor"] + " · " + n["decisao"] + " · " + n["instante"][:16])
            st.text(n["texto"])
