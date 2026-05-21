import streamlit as st
import camelot
import pandas as pd
import tempfile
import os

st.set_page_config(page_title="PDF → Excel (FMEA)", layout="wide")

st.title("📄 Conversor de PDF para Excel (Tabelas)")
st.write("Upload de PDF com tabelas (ex: FMEA) e conversão automática usando Camelot.")

uploaded_file = st.file_uploader("Envie o arquivo PDF", type=["pdf"])

if uploaded_file:
    
    # Salva PDF temporariamente
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        pdf_path = tmp.name

    st.info("📊 Processando PDF... pode levar alguns segundos (~150 páginas).")

    try:
        # EXTRAÇÃO (modo lattice — melhor para seu caso)
        tables = camelot.read_pdf(
            pdf_path,
            pages="all",
            flavor="lattice",
            line_scale=40
        )

        st.success(f"✅ {len(tables)} tabelas detectadas!")

        dfs = []

        for i, table in enumerate(tables):
            df = table.df

            # Remove linhas totalmente vazias
            df = df.replace('', pd.NA).dropna(how='all')

            dfs.append(df)

        if dfs:
            # Junta tudo
            final_df = pd.concat(dfs, ignore_index=True)

            # Limpeza básica
            final_df = final_df.dropna(how='all')

            # Salva Excel
            output_file = "resultado.xlsx"
            final_df.to_excel(output_file, index=False)

            st.success("✅ Conversão concluída!")

            # Preview
            st.subheader("🔍 Pré-visualização")
            st.dataframe(final_df.head(20))

            # Download
            with open(output_file, "rb") as f:
                st.download_button(
                    label="📥 Baixar Excel",
                    data=f,
                    file_name="tabelas_extraidas.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

        else:
            st.error("❌ Nenhuma tabela detectada.")

    except Exception as e:
        st.error(f"Erro ao processar: {e}")

    finally:
        os.remove(pdf_path)