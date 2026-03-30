import streamlit as st
import pandas as pd
from datetime import datetime
from banco import inicializar, ler_aba, salvar_aba

# Inicializa planilhas
inicializar()
st.set_page_config(page_title="Cotação de Medicamentos", layout="centered")
st.title("💊 Sistema de Cotação de Medicamentos")

# ---------------- MENU ----------------
menu = st.sidebar.selectbox("Menu", [
    "Cadastrar Produto",
    "Cadastrar Fornecedor",
    "Nova Cotação em Lote",
    "Comparar Preços"
])

# ---------------- CADASTRO DE PRODUTO ----------------
if menu == "Cadastrar Produto":
    st.header("Cadastro de Produto")
    produtos = ler_aba("produtos")

    def salvar_produto():
        nome = st.session_state.produto_input
        if nome.strip() == "":
            st.warning("Digite um nome válido.")
        elif nome in produtos["nome"].values:
            st.warning("Produto já existe!")
        else:
            novo = pd.DataFrame([[len(produtos)+1, nome]], columns=["id", "nome"])
            produtos_df = pd.concat([produtos, novo], ignore_index=True)
            salvar_aba(produtos_df, "produtos")
            st.success("Produto cadastrado!")
            st.session_state.produto_input = ""  # limpa campo

    with st.form("form_produto"):
        st.text_input(
            "Nome do produto",
            key="produto_input",
            value=st.session_state.get("produto_input", "")
        )
        st.form_submit_button("Salvar Produto", on_click=salvar_produto)

# ---------------- CADASTRO DE FORNECEDOR ----------------
elif menu == "Cadastrar Fornecedor":
    st.header("Cadastro de Fornecedor")
    fornecedores = ler_aba("fornecedores")

    def salvar_fornecedor():
        nome = st.session_state.fornecedor_input
        if nome.strip() == "":
            st.warning("Digite um nome válido.")
        elif nome in fornecedores["nome"].values:
            st.warning("Fornecedor já existe!")
        else:
            novo = pd.DataFrame([[len(fornecedores)+1, nome]], columns=["id", "nome"])
            fornecedores_df = pd.concat([fornecedores, novo], ignore_index=True)
            salvar_aba(fornecedores_df, "fornecedores")
            st.success("Fornecedor cadastrado!")
            st.session_state.fornecedor_input = ""  # limpa campo

    with st.form("form_fornecedor"):
        st.text_input(
            "Nome do fornecedor",
            key="fornecedor_input",
            value=st.session_state.get("fornecedor_input", "")
        )
        st.form_submit_button("Salvar Fornecedor", on_click=salvar_fornecedor)

# ---------------- NOVA COTAÇÃO EM LOTE ----------------
elif menu == "Nova Cotação em Lote":
    st.header("Nova Cotação em Lote")
    produtos = ler_aba("produtos")
    fornecedores = ler_aba("fornecedores")

    if produtos.empty or fornecedores.empty:
        st.warning("Cadastre produtos e fornecedores primeiro.")
    else:
        produtos_selecionados = st.multiselect("Produtos", produtos["nome"].tolist())
        fornecedores_selecionados = st.multiselect("Fornecedores", fornecedores["nome"].tolist())
        icms = st.number_input("ICMS (%)", min_value=0.0)

        tabela = []
        if len(produtos_selecionados) > 0 and len(fornecedores_selecionados) > 0:
            st.subheader("Preencha os valores unitários e quantidades")
            for produto in produtos_selecionados:
                for fornecedor in fornecedores_selecionados:
                    col1, col2 = st.columns(2)
                    with col1:
                        valor_unitario = st.number_input(
                            f"Valor {produto} / {fornecedor}",
                            min_value=0.0,
                            key=f"valor_{produto}_{fornecedor}"
                        )
                    with col2:
                        quantidade = st.number_input(
                            f"Qtd {produto} / {fornecedor}",
                            min_value=1,
                            key=f"qtd_{produto}_{fornecedor}"
                        )
                    tabela.append([produto, fornecedor, valor_unitario, quantidade])

            def salvar_cotacoes():
                df = ler_aba("cotacoes")
                if "data" not in df.columns:
                    df["data"] = pd.NaT
                agora = datetime.now()
                novas_linhas = []
                for linha in tabela:
                    produto, fornecedor, valor_unitario, quantidade = linha
                    valor_final = valor_unitario * (1 - icms/100)  # ICMS subtraído
                    total = valor_final * quantidade
                    novas_linhas.append([produto, fornecedor, valor_unitario, quantidade, icms, valor_final, total, agora])
                df_novas = pd.DataFrame(novas_linhas, columns=df.columns)
                df = pd.concat([df, df_novas], ignore_index=True)
                salvar_aba(df, "cotacoes")
                st.success("Todas as cotações foram salvas com sucesso!")

            st.button("Salvar Todas as Cotações", on_click=salvar_cotacoes)

# ---------------- COMPARAÇÃO DE PREÇOS ----------------
elif menu == "Comparar Preços":
    st.header("Comparação de Preços")
    df = ler_aba("cotacoes")
    if df.empty:
        st.warning("Nenhuma cotação cadastrada.")
    else:
        with st.form("form_comparacao"):
            produto = st.selectbox("Selecione o produto", df["produto"].unique())
            submit = st.form_submit_button("Comparar")
            if submit:
                filtro = df[df["produto"] == produto]
                filtro['data'] = pd.to_datetime(filtro['data'], errors='coerce')
                min_data = filtro['data'].min().date()
                max_data = filtro['data'].max().date()
                data_selecionada = st.date_input(
                    "Selecione a data da cotação",
                    value=max_data,
                    min_value=min_data,
                    max_value=max_data
                )
                filtro = filtro[filtro['data'].dt.date == data_selecionada]
                if filtro.empty:
                    st.warning("Nenhuma cotação encontrada para esta data.")
                else:
                    st.subheader("Resultados")
                    st.dataframe(filtro.reset_index(drop=True))
                    melhor_linha = filtro.loc[filtro["valor_final"].idxmin()]
                    st.markdown("### 🥇 Melhor opção encontrada")
                    st.write(f"💊 Produto: **{produto}**")
                    st.write(f"🏢 Fornecedor: **{melhor_linha['fornecedor']}**")
                    st.write(f"💰 Preço final: **R$ {melhor_linha['valor_final']:.2f}**")