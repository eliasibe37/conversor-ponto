import streamlit as st

st.set_page_config(page_title="Portal de Operações", layout="wide", page_icon="🚌")

# ===== Estilo moderno =====
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

        .stApp {
            background:
                radial-gradient(900px 500px at 85% -10%, rgba(45, 212, 191, 0.35), transparent 60%),
                radial-gradient(800px 480px at -10% 30%, rgba(0, 196, 180, 0.22), transparent 60%),
                radial-gradient(700px 420px at 50% 115%, rgba(15, 118, 110, 0.18), transparent 60%),
                linear-gradient(135deg, #f0fdfa 0%, #ecfeff 45%, #f8fafc 100%);
            background-attachment: fixed;
        }

        /* Cabeçalho */
        .hero {
            background:
                linear-gradient(100deg, rgba(15,118,110,0.94) 0%, rgba(0,196,180,0.82) 52%, rgba(45,212,191,0.35) 100%),
                url('https://parvitransportes.com.br/wp-content/uploads/2024/08/3-onibus-1024x512.jpg');
            background-size: cover;
            background-position: center right;
            border-radius: 20px;
            padding: 36px 40px;
            color: white;
            margin-bottom: 28px;
            box-shadow: 0 18px 40px rgba(0, 196, 180, 0.28);
            display: flex;
            align-items: center;
            gap: 22px;
        }
        .hero .logo {
            background: white;
            border-radius: 14px;
            padding: 12px 16px;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.18);
            flex-shrink: 0;
        }
        .hero .logo img { height: 52px; width: auto; display: block; }
        .hero h1 { margin: 0; font-size: 2.1rem; font-weight: 800; letter-spacing: -0.5px; }
        .hero p  { margin: 8px 0 0 0; font-size: 1rem; opacity: 0.95; }

        /* Cartões */
        .card {
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(226, 232, 240, 0.9);
            border-radius: 16px;
            padding: 26px 22px 18px 22px;
            height: 190px;
            text-align: center;
            transition: all 0.25s ease;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
        }
        .card:hover {
            transform: translateY(-6px);
            box-shadow: 0 16px 32px rgba(0, 196, 180, 0.22);
            border-color: #00c4b4;
        }
        .card .icone { font-size: 2rem; margin-bottom: 10px; }
        .card h3 { color: #0f172a; font-size: 1.08rem; font-weight: 700; margin: 0 0 6px 0; }
        .card p  { color: #64748b; font-size: 0.85rem; margin: 0; line-height: 1.45; }

        /* Botões */
        div[data-testid="stButton"] { width: 100% !important; }
        div[data-testid="stButton"] > button {
            background: linear-gradient(120deg, #00c4b4, #0d9488) !important;
            color: white !important;
            width: 100% !important;
            min-height: 48px;
            border: none !important;
            border-radius: 10px !important;
            padding: 12px 16px !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            white-space: normal !important;
            line-height: 1.3 !important;
            transition: all 0.2s ease;
            box-shadow: 0 6px 14px rgba(0, 196, 180, 0.30);
        }
        div[data-testid="stButton"] > button p {
            white-space: normal !important;
            margin: 0 !important;
        }
        div[data-testid="stButton"] > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(0, 196, 180, 0.40);
        }

        /* Rodapé */
        .rodape {
            text-align: center;
            color: #94a3b8;
            font-size: 0.8rem;
            margin-top: 34px;
        }
    </style>
""", unsafe_allow_html=True)

# ===== Cabeçalho =====
st.markdown("""
    <div class="hero">
        <div class="logo">
            <img src="https://lcdiesel.com.br/img/clients/client-parvi.png" alt="Parvi Transportes">
        </div>
        <div>
            <h1>Portal de Operações</h1>
            <p>Utilitários da equipe de Planejamento · Parvi Transportes</p>
        </div>
    </div>
""", unsafe_allow_html=True)

# ===== Ferramentas =====
apps = [
    ("⚙️", "Sem Movimento", "Controle de dias em aberto.", "pages/Sem_Movimento.py", "Gerar dias Sem Movimento"),
    ("📋", "Listagem de Movimentos", "Tratamento de arquivos TXT de ponto.", "pages/Listagem_De_Movimentos.py", "Listar Frequência"),
    ("📄", "Unificador De PDF", "Agrupamento ágil de PDF.", "pages/Unificador_De_PDF.py", "Unir PDF"),
    ("🔄", "Conversor De PDF", "Converter PDF em Excel.", "pages/Conversor_De_Registros_De_Ponto.py", "Converter"),
    ("📅", "Folgas Trabalhadas", "Análise de folgas trabalhadas.", "pages/Folgas_Trabalhadas.py", "Analisar"),
    ("📈", "Resumo Do Acumulado", "Compare o resumo mensalmente.", "pages/Comparativo_Mensal.py", "Resumo Do Acumulado"),
    ("📊", "Análise Financeira", "Painel gerencial de indicadores.", "pages/Análise_Financeira.py", "Abrir Análise Financeira"),
]

cols = st.columns(3)
for i, app in enumerate(apps):
    with cols[i % 3]:
        st.markdown(
            f'<div class="card"><div class="icone">{app[0]}</div>'
            f'<h3>{app[1]}</h3><p>{app[2]}</p></div>',
            unsafe_allow_html=True,
        )
        if st.button(app[4], key=f"btn_{i}"):
            st.switch_page(app[3])
        st.write("")

st.markdown(
    '<div class="rodape">Portal de Operações · Planejamento Parvi Transportes</div>',
    unsafe_allow_html=True,
)
