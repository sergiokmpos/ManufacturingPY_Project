import streamlit as st
import pandas as pd

from core.solver import solve_heijunka
from visualization.kpis import show_kpis
from visualization.gantt import show_gantt

st.set_page_config(
    page_title="Heijunka Sequencing System",
    layout="wide"
)

# ==========================================
# HEADER
# ==========================================

st.title("Heijunka Sequencing System")

st.markdown("""
Sistema avançado de nivelamento e sequenciamento produtivo
com otimização multicritério.
""")

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.header("Configurações")

peso_setup = st.sidebar.slider(
    "Peso Setup",
    1,
    100,
    70
)

peso_mix = st.sidebar.slider(
    "Peso Nivelamento",
    1,
    100,
    30
)

# ==========================================
# DADOS
# ==========================================

st.subheader("Produtos")

produtos_df = st.data_editor(
    pd.DataFrame({
        "Produto": ["A", "B", "C", "D"],
        "Classe": [2, 2, 1, 0],
        "Demanda": [4, 4, 6, 6]
    }),
    num_rows="dynamic",
    use_container_width=True
)

# ==========================================
# SETUP MATRIX
# ==========================================

st.subheader("Matriz de Setup")

produtos = produtos_df["Produto"].tolist()

setup_df = st.data_editor(
    pd.DataFrame(
        0,
        index=produtos,
        columns=produtos
    ),
    use_container_width=True
)

# ==========================================
# EXECUÇÃO
# ==========================================

if st.button("Executar Otimização"):

    resultado = solve_heijunka(
        produtos_df,
        setup_df,
        peso_setup,
        peso_mix
    )

    if resultado["status"]:

        st.success("Sequenciamento otimizado com sucesso")

        st.dataframe(
            resultado["sequencia_df"],
            use_container_width=True,
            height=500
        )

        show_kpis(resultado)

        show_gantt(resultado)

    else:

        st.error(resultado["erro"])