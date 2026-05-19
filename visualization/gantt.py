import plotly.express as px


def show_gantt(resultado):

    df = resultado["sequencia_df"]

    fig = px.timeline(
        df,
        x_start="Slot",
        x_end=df["Slot"] + 1,
        y="Produto",
        color="Produto"
    )

    fig.update_layout(
        height=500,
        title="Sequenciamento Heijunka"
    )

    return fig