import streamlit as st

# Importação dos módulos
from modules.heijunka import heijunka_app

st.set_page_config(
    page_title="Manufacturing Toolbox",
    layout="wide"
)

st.title("🏭 Manufacturing Toolbox")
st.caption("Plataforma integrada de ferramentas Lean & Manufatura")

# ===============================
# MENU LATERAL
# ===============================

st.sidebar.title("📂 Funções de Manufatura")

menu = st.sidebar.radio(
    "Selecione a função:",
    [
        "🏠 Home",
        "📦 Heijunka Avançado",
        "⏱️ Takt Time (em breve)",
        "📊 OEE (em breve)",
        "⚙️ Balanceamento de Linha (em breve)",
    ]
)

# ===============================
# NAVEGAÇÃO
# ===============================

if menu == "🏠 Home":
    st.header("Bem-vindo 👋")
    st.markdown("""
    Esta aplicação reúne **ferramentas avançadas de manufatura** em um único ambiente.

    ✅ Lean Manufacturing  
    ✅ GPMS / TPS  
    ✅ Planejamento executável  
    ✅ Baseado em dados  

    👉 Use o menu lateral para escolher a função.
    """)

elif menu == "📦 Heijunka Avançado":
    heijunka_app()

else:
    st.info("🚧 Função em desenvolvimento")