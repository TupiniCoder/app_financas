import streamlit as st
import pandas as pd
from adaptadores.saida.google_sheets_adapter import GoogleSheetsAdapter
from core.casos_de_uso.exibir_relatorio_uc import RelatoriosUC

st.set_page_config(page_title="Meu Financeiro", page_icon="💰", layout="wide")
st.title("📊 Dashboard Financeiro Pessoal")

# 1. CONSTRUÍMOS O NÚCLEO (Apenas uma vez)
@st.cache_resource
def iniciar_sistema():
    # O Streamlit entrega os secrets para o Adaptador
    repositorio = GoogleSheetsAdapter(credenciais_dict=st.secrets["gcp_service_account"])
    caso_de_uso = RelatoriosUC(planilha=repositorio)
    return caso_de_uso

caso_de_uso_resumo = iniciar_sistema()

# 2. BARRA LATERAL (Filtros Simples)
st.sidebar.header("Filtros")
ano_selecionado = st.sidebar.selectbox("Ano", [2024, 2025, 2026])
mes_selecionado = st.sidebar.selectbox("Mês", list(range(1, 13)))

# 3. O STREAMLIT PEDE SOCORRO AO CASO DE USO
# O Streamlit não sabe calcular nada, ele só recebe o DTO (Dicionário com a resposta pronta)
if st.button("Buscar Dados"):
    
    # O Caso de Uso vai no banco, instancia a Entidade ResumoFinanceiro, faz a matemática e devolve!
    resultado = caso_de_uso_resumo.exibir_relatorio(mes_selecionado, ano_selecionado)
    
    if not resultado:
        st.info("Nenhum dado encontrado para este período.")
        st.stop()

    # 4. EXIBINDO NA TELA (O Streamlit só desenha)
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Receita", f"R$ {resultado['total_receita']:.2f}")
    col2.metric("Despesa", f"R$ {resultado['total_despesa']:.2f}")
    col3.metric("Saldo", f"R$ {resultado['saldo']:.2f}")
    col4.metric("Despesa % Receita", f"{resultado['percentual_despesa']:.2f}%")
    col5.metric("Pior Categoria", f"{resultado['categoria_mais_dispendiosa']}")

    st.divider()

    # 5. GRÁFICO (O Caso de Uso pode devolver as despesas já somadas por categoria)
    st.subheader("Despesas por Categoria")
    
    # O Pandas é usado aqui APENAS para desenhar o gráfico visualmente, não para regra de negócio
    df_grafico = pd.DataFrame(resultado['gastos_por_categoria'].items(), columns=['Categoria', 'Valor'])
    st.bar_chart(df_grafico, x="Categoria", y="Valor")