import streamlit as st
import pandas as pd

from core.solver import solve_heijunka
from visualization.kpis import show_kpis
from visualization.gantt import show_gantt


def heijunka_app():

    st.title("Heijunka Sequencing System")

    st.subheader("Produtos")

    produtos_df = st.data_editor(
        pd.DataFrame({
            "Produto": ["A", "B", "C", "D"],
            "Classe": [2, 2, 1, 0],
            "Demanda": [4, 4, 6, 6]
        }),
        use_container_width=True
    )

    produtos = produtos_df["Produto"].tolist()

    st.subheader("Matriz de Setup")

    setup_df = st.data_editor(
        pd.DataFrame(
            0,
            index=produtos,
            columns=produtos
        ),
        use_container_width=True
    )

    if st.button("Executar Otimização"):

        resultado = solve_heijunka(
            produtos_df,
            setup_df,
            70,
            30
        )

        if resultado["status"]:

            st.success(
                "Sequenciamento otimizado"
            )

            st.dataframe(
                resultado["sequencia_df"],
                use_container_width=True
            )

            show_kpis(
                resultado,
                setup_df
            )

            show_gantt(resultado)

        else:

            st.error(
                resultado["erro"]
            )