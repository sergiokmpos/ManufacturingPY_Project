from ortools.sat.python import cp_model
import pandas as pd


def solve_heijunka(
    produtos_df,
    setup_df,
    peso_setup,
    peso_mix
):

    produtos = produtos_df["Produto"].tolist()

    demanda = dict(
        zip(
            produtos_df["Produto"],
            produtos_df["Demanda"]
        )
    )

    classe = dict(
        zip(
            produtos_df["Produto"],
            produtos_df["Classe"]
        )
    )

    num_slots = sum(demanda.values())

    model = cp_model.CpModel()

    x = {}

    for p in produtos:
        for s in range(num_slots):
            x[(p, s)] = model.NewBoolVar(
                f"x_{p}_{s}"
            )

    # ==================================
    # SLOT ÚNICO
    # ==================================

    for s in range(num_slots):
        model.Add(
            sum(x[(p, s)] for p in produtos) == 1
        )

    # ==================================
    # DEMANDA
    # ==================================

    for p in produtos:
        model.Add(
            sum(x[(p, s)] for s in range(num_slots))
            == demanda[p]
        )

    # ==================================
    # RESTRIÇÃO GRANDES
    # ==================================

    grandes = [
        p for p in produtos
        if classe[p] == 2
    ]

    for s in range(num_slots - 1):

        model.Add(
            sum(x[(p, s)] for p in grandes)
            +
            sum(x[(p, s + 1)] for p in grandes)
            <= 1
        )

    # ==================================
    # SETUP
    # ==================================

    setup_terms = []

    for s in range(num_slots - 1):

        for p1 in produtos:
            for p2 in produtos:

                custo = int(
                    setup_df.loc[p1, p2]
                )

                aux = model.NewBoolVar(
                    f"setup_{p1}_{p2}_{s}"
                )

                model.Add(
                    aux <= x[(p1, s)]
                )

                model.Add(
                    aux <= x[(p2, s + 1)]
                )

                model.Add(
                    aux >=
                    x[(p1, s)]
                    +
                    x[(p2, s + 1)]
                    - 1
                )

                setup_terms.append(
                    custo * aux
                )

    # ==================================
    # NIVELAMENTO
    # ==================================

    mix_terms = []

    for p in produtos:

        ideal = num_slots / demanda[p]

        for s1 in range(num_slots):
            for s2 in range(s1 + 1, num_slots):

                dist = s2 - s1

                penalty = abs(dist - ideal)

                aux = model.NewBoolVar(
                    f"mix_{p}_{s1}_{s2}"
                )

                model.Add(
                    aux <= x[(p, s1)]
                )

                model.Add(
                    aux <= x[(p, s2)]
                )

                model.Add(
                    aux >=
                    x[(p, s1)]
                    +
                    x[(p, s2)]
                    - 1
                )

                mix_terms.append(
                    int(penalty * 10) * aux
                )

    # ==================================
    # OBJETIVO
    # ==================================

    model.Minimize(
        peso_setup * sum(setup_terms)
        +
        peso_mix * sum(mix_terms)
    )

    solver = cp_model.CpSolver()

    solver.parameters.max_time_in_seconds = 30

    status = solver.Solve(model)

    if status not in (
        cp_model.OPTIMAL,
        cp_model.FEASIBLE
    ):

        return {
            "status": False,
            "erro": (
                "Modelo inviável. "
                "Revise restrições ou demandas."
            )
        }

    sequencia = []

    for s in range(num_slots):

        for p in produtos:

            if solver.Value(x[(p, s)]):

                sequencia.append(p)

    resultado_df = pd.DataFrame({
        "Slot": range(1, num_slots + 1),
        "Produto": sequencia
    })

    return {
        "status": True,
        "sequencia_df": resultado_df,
        "setup_total": solver.ObjectiveValue()
    }