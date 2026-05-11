import streamlit as st
import pandas as pd
from ortools.sat.python import cp_model


def heijunka_app():
    st.header("📦 Heijunka Avançado")
    st.markdown(
        "Sequenciamento Heijunka considerando mix, restrições físicas e setup dependente de sequência."
    )

    # ===============================
    # 1️⃣ Dados dos Produtos
    # ===============================
    st.subheader("1️⃣ Produtos")

    produtos_df = st.data_editor(
        pd.DataFrame({
            "Produto": ["A", "B", "C", "D"],
            "Tamanho": ["grande", "grande", "medio", "pequeno"],
            "Demanda": [4, 4, 6, 6]
        }),
        num_rows="dynamic",
        use_container_width=True
    )

    produtos = produtos_df["Produto"].tolist()
    demanda = dict(zip(produtos_df["Produto"], produtos_df["Demanda"]))
    tamanho = dict(zip(produtos_df["Produto"], produtos_df["Tamanho"]))
    num_slots = int(sum(demanda.values()))

    # ===============================
    # 2️⃣ Setup dependente de sequência
    # ===============================
    st.subheader("2️⃣ Setup Dependente de Sequência (minutos)")

    setup_df = st.data_editor(
        pd.DataFrame(0, index=produtos, columns=produtos),
        use_container_width=True
    )

    setup = {(i, j): int(setup_df.loc[i, j]) for i in produtos for j in produtos}

    # ===============================
    # 3️⃣ Executar Heijunka
    # ===============================
    if st.button("🚀 Gerar Heijunka"):
        model = cp_model.CpModel()

        # Variáveis: x[p, s]
        x = {}
        for p in produtos:
            for s in range(num_slots):
                x[(p, s)] = model.NewBoolVar(f"x_{p}_{s}")

        # Cada slot recebe exatamente 1 produto
        for s in range(num_slots):
            model.Add(sum(x[(p, s)] for p in produtos) == 1)

        # Atender demanda
        for p in produtos:
            model.Add(sum(x[(p, s)] for s in range(num_slots)) == demanda[p])

        # Restrição: produto grande não pode ser consecutivo
        grandes = [p for p in produtos if tamanho[p] == "grande"]
        for s in range(num_slots - 1):
            model.Add(
                sum(x[(p, s)] for p in grandes) +
                sum(x[(p, s + 1)] for p in grandes)
                <= 1
            )

        # Função objetivo: minimizar setup total
        setup_terms = []
        for s in range(num_slots - 1):
            for p1 in produtos:
                for p2 in produtos:
                    custo = setup[(p1, p2)]
                    if custo > 0:
                        aux = model.NewBoolVar(f"setup_{p1}_{p2}_{s}")
                        model.Add(aux <= x[(p1, s)])
                        model.Add(aux <= x[(p2, s + 1)])
                        model.Add(aux >= x[(p1, s)] + x[(p2, s + 1)] - 1)
                        setup_terms.append(custo * aux)

        model.Minimize(sum(setup_terms))

        # Solver
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10
        solver.parameters.num_search_workers = 8

        status = solver.Solve(model)

        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            sequencia = []
            for s in range(num_slots):
                for p in produtos:
                    if solver.Value(x[(p, s)]) == 1:
                        sequencia.append(p)

            resultado = pd.DataFrame({
                "Slot": range(1, num_slots + 1),
                "Produto": sequencia,
                "Tamanho": [tamanho[p] for p in sequencia]
            })

            st.success("✅ Heijunka gerado com sucesso")
            st.dataframe(resultado, use_container_width=True)

            setup_total = sum(
                setup[(sequencia[i], sequencia[i + 1])]
                for i in range(len(sequencia) - 1)
            )

            st.metric("⏱️ Setup total (min)", setup_total)

        else:
            st.error("❌ Nenhuma solução viável encontrada.")