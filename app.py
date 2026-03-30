import streamlit as st
import pandas as pd
from banco import inicializar, ler_aba, salvar_aba

inicializar()

st.title("💊 Sistema de Cotação de Medicamentos")

menu = st.sidebar.selectbox("Menu", [
    "Cadastrar Produto",
    "Cadastrar Fornecedor",
    "Nova Cotação",
    "Comparar Preços"
])

# ---------------- PRODUTOS ----------------
if menu == "Cadastrar Produto":
    st.header("Cadastro de Produto")

    nome = st.text_input("Nome do produto")

    if st.button("Salvar"):
        df = ler_aba("produtos")

        if nome in df["nome"].values:
            st.warning("Produto já existe!")
        else:
            novo = pd.DataFrame([[len(df)+1, nome]], columns=["id", "nome"])
            df = pd.concat([df, novo], ignore_index=True)
            salvar_aba(df, "produtos")
            st.success("Produto cadastrado!")

# ---------------- FORNECEDORES ----------------
elif menu == "Cadastrar Fornecedor":
    st.header("Cadastro de Fornecedor")

    nome = st.text_input("Nome do fornecedor")

    if st.button("Salvar"):
        df = ler_aba("fornecedores")

        if nome in df["nome"].values:
            st.warning("Fornecedor já existe!")
        else:
            novo = pd.DataFrame([[len(df)+1, nome]], columns=["id", "nome"])
            df = pd.concat([df, novo], ignore_index=True)
            salvar_aba(df, "fornecedores")
            st.success("Fornecedor cadastrado!")

# ---------------- COTAÇÃO ----------------
elif menu == "Nova Cotação":
    st.header("Nova Cotação")

    produtos = ler_aba("produtos")
    fornecedores = ler_aba("fornecedores")

    produto = st.selectbox("Produto", produtos["nome"])
    fornecedor = st.selectbox("Fornecedor", fornecedores["nome"])

    valor_unitario = st.number_input("Valor Unitário", min_value=0.0)
    quantidade = st.number_input("Quantidade", min_value=1)
    icms = st.number_input("ICMS (%)", min_value=0.0)

    if st.button("Salvar Cotação"):
        valor_final = valor_unitario + (valor_unitario * icms / 100)
        total = valor_final * quantidade

        df = ler_aba("cotacoes")

        nova = pd.DataFrame([[
            produto, fornecedor, valor_unitario,
            quantidade, icms, valor_final, total
        ]], columns=df.columns)

        df = pd.concat([df, nova], ignore_index=True)
        salvar_aba(df, "cotacoes")

        st.success("Cotação salva!")

# ---------------- COMPARAÇÃO ----------------
elif menu == "Comparar Preços":
    st.header("Comparação de Preços")

    df = ler_aba("cotacoes")

    if df.empty:
        st.warning("Nenhuma cotação cadastrada.")
    else:
        produto = st.selectbox("Selecione o produto", df["produto"].unique())

        filtro = df[df["produto"] == produto]

        menor = filtro["valor_final"].min()

        st.subheader("Resultados:")
        st.dataframe(filtro)

        st.success(f"💰 Melhor preço: R$ {menor:.2f}")