import pandas as pd
import os

ARQUIVO = "dados.xlsx"

def inicializar():
    if not os.path.exists(ARQUIVO):
        with pd.ExcelWriter(ARQUIVO, engine="openpyxl") as writer:
            pd.DataFrame(columns=["id", "nome"]).to_excel(writer, sheet_name="produtos", index=False)
            pd.DataFrame(columns=["id", "nome"]).to_excel(writer, sheet_name="fornecedores", index=False)
            pd.DataFrame(columns=[
                "produto", "fornecedor", "valor_unitario",
                "quantidade", "icms", "valor_final", "total"
            ]).to_excel(writer, sheet_name="cotacoes", index=False)

def ler_aba(nome):
    return pd.read_excel(ARQUIVO, sheet_name=nome, engine ="openpyxl")

def salvar_aba(df, nome):
    with pd.ExcelWriter(ARQUIVO, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name=nome, index=False)