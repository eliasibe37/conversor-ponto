import streamlit as st

st.set_page_config(page_title="Portal de Operações", layout="wide")

def manutencao():
    st.title("Portal de Operações")
    st.info("Sistema em manutenção. Volte mais tarde.")

pagina = st.navigation([st.Page(manutencao, title="Manutenção", default=True)])
pagina.run()
