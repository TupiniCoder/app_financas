# A Fábrica é o único lugar "sujo" que importa os adaptadores
from adaptadores.saida.google_sheets_adapter import GoogleSheetsAdapter
from core.casos_de_uso.exibir_relatorio_uc import RelatoriosUC
import streamlit as st

def montar_relatorios() -> RelatoriosUC:
    """Instancia as dependências e retorna o Caso de Uso pronto"""
    credenciais = st.secrets["gcp_service_account"]
    repositorio = GoogleSheetsAdapter(credenciais_dict=credenciais)
    
    return RelatoriosUC(planilha=repositorio)