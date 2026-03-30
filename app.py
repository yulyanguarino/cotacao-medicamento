import streamlit as st
import pandas as pd
from banco import inicializar, ler_aba, salvar_aba

inicializar()
st.set_page_config(page_title="Cotação de Medicamentos", layout="centered")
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
    produtos = ler_aba("produtos")

    with st.form(key="form_produto"):
        nome = st.text_input("Nome do produto")
        submit_produto = st.form_submit_button("Salvar Produto")

        if submit_produto:
            if nome.strip() == "":
                st.warning("Digite um nome válido.")
            elif nome in produtos["nome"].values:
                st.warning("Produto já existe!")
            else:
                novo = pd.DataFrame([[len(produtos)+1, nome]], columns=["id", "nome"])
                produtos = pd.concat([produtos, novo], ignore_index=True)
                salvar_aba(produtos, "produtos")
                st.success("Produto cadastrado!")

# ---------------- FORNECEDORES ----------------
elif menu == "Cadastrar Fornecedor":
    st.header("Cadastro de Fornecedor")
    fornecedores = ler_aba("fornecedores")

    with st.form(key="form_fornecedor"):
        nome = st.text_input("Nome do fornecedor")
        submit_fornecedor = st.form_submit_button("Salvar Fornecedor")

        if submit_fornecedor:
            if nome.strip() == "":
                st.warning("Digite um nome válido.")
            elif nome in fornecedores["nome"].values:
                st.warning("Fornecedor já existe!")
            else:
                novo = pd.DataFrame([[len(fornecedores)+1, nome]], columns=["id", "nome"])
                fornecedores = pd.concat([fornecedores, novo], ignore_index=True)
                salvar_aba(fornecedores, "fornecedores")
                st.success("Fornecedor cadastrado!")

# ---------------- COTAÇÃO ----------------
elif menu == "Nova Cotação":
    st.header("Nova Cotação")
    produtos = ler_aba("produtos")
    fornecedores = ler_aba("fornecedores")

    if produtos.empty or fornecedores.empty:
        st.warning("Cadastre produtos e fornecedores primeiro.")
    else:
        produto = st.selectbox("Produto", produtos["nome"])
        fornecedor = st.selectbox("Fornecedor", fornecedores["nome"])
        valor_unitario = st.number_input("Valor Unitário", min_value=0.0)
        quantidade = st.number_input("Quantidade", min_value=1)
        icms = st.number_input("ICMS (%)", min_value=0.0)

        if st.button("Salvar Cotação"):
            valor_final = valor_unitario * (1- icms / 100)
            total = valor_final * quantidade

            df = ler_aba("cotacoes")
            nova = pd.DataFrame([[
                produto, fornecedor, valor_unitario,
                quantidade, icms, valor_final, total
            ]], columns=df.columns)

            df = pd.concat([df, nova], ignore_index=True)
            salvar_aba(df, "cotacoes")
            st.success("Cotação salva com sucesso!")

# ---------------- COMPARAÇÃO ----------------
elif menu == "Comparar Preços":
    st.header("Comparação de Preços")
    df = ler_aba("cotacoes")

    if df.empty:
        st.warning("Nenhuma cotação cadastrada.")
    else:
        produto = st.selectbox("Selecione o produto", df["produto"].unique())
        filtro = df[df["produto"] == produto]

        st.subheader("Resultados")
        st.dataframe(filtro)

        # Melhor preço
        melhor_linha = filtro.loc[filtro["valor_final"].idxmin()]
        melhor_preco = melhor_linha["valor_final"]
        melhor_fornecedor = melhor_linha["fornecedor"]

        st.markdown("### 🥇 Melhor opção encontrada")
        st.write(f"💊 Produto: **{produto}**")
        st.write(f"🏢 Fornecedor: **{melhor_fornecedor}**")
        st.write(f"💰 Preço final: **R$ {melhor_preco:.2f}**")