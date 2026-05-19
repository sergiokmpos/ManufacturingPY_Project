import streamlit as st
import pandas as pd


def calcular_setup_total(sequencia, setup_df):

    total = 0

    for i in range(len(sequencia) - 1):

        p1 = sequencia[i]
        p2 = sequencia[i + 1]

        total += int(setup_df.loc[p1, p2])

    return total


def calcular_trocas(sequencia):

    trocas = 0

    for i in range(len(sequencia) - 1):

        if sequencia[i] != sequencia[i + 1]:
            trocas += 1

    return trocas


def calcular_nivelamento(sequencia):

    posicoes = {}

    for idx, produto in enumerate(sequencia):

        if produto not in posicoes:
            posicoes[produto] = []

        posicoes[produto].append(idx)

    desvios = []

    for produto, lista in posicoes.items():

        if len(lista) > 1:

            distancias = [
                lista[i + 1] - lista[i]
                for i in range(len(lista) - 1)
            ]

            media = sum(distancias) / len(distancias)

            variancia = sum(
                (d - media) ** 2
                for d in distancias
            ) / len(distancias)

            desvios.append(variancia)

    if len(desvios) == 0:
        return 100.0

    score = max(
        0,
        100 - (sum(desvios) / len(desvios))
    )

    return round(score, 2)


def show_kpis(resultado, setup_df):

    sequencia_df = resultado["sequencia_df"]

    sequencia = sequencia_df["Produto"].tolist()

    setup_total = calcular_setup_total(
        sequencia,
        setup_df
    )

    trocas = calcular_trocas(
        sequencia
    )

    nivelamento = calcular_nivelamento(
        sequencia
    )

    setup_medio = round(
        setup_total / max(trocas, 1),
        2
    )

    # ==========================================
    # KPI CARDS
    # ==========================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Setup Total",
        f"{setup_total} min"
    )

    col2.metric(
        "Trocas",
        trocas
    )

    col3.metric(
        "Setup Médio",
        f"{setup_medio} min"
    )

    col4.metric(
        "Nivelamento",
        f"{nivelamento}%"
    )

    st.divider()

    # ==========================================
    # DISTRIBUIÇÃO DO MIX
    # ==========================================

    st.subheader("Distribuição do Mix")

    mix_df = (
        sequencia_df["Produto"]
        .value_counts()
        .reset_index()
    )

    mix_df.columns = [
        "Produto",
        "Quantidade"
    ]

    st.bar_chart(
        mix_df.set_index("Produto")
    )