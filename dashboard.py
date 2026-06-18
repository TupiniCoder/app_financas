import streamlit as st
import pandas as pd
from factory.factory_relatorio import montar_relatorios
import locale


locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')

st.set_page_config(page_title="Meu Financeiro", page_icon="💰", layout="wide")


def checar_senha():
    def verificar_senha():
        if st.session_state["senha_digitada"] == st.secrets["senha_dashboard"]:
            st.session_state["autenticado"] = True
            del st.session_state["senha_digitada"] 
        else:
            st.session_state["autenticado"] = False

    if st.session_state.get("autenticado", False):
        return True

    st.title("🔒 Acesso Restrito")
    st.text_input(
        "Digite a senha para acessar o painel:", 
        type="password", 
        on_change=verificar_senha, 
        key="senha_digitada"
    )
    if "autenticado" in st.session_state and not st.session_state["autenticado"]:
        st.error("Senha incorreta.")
    return False

if not checar_senha():
    st.stop() # Trava a execução aqui se não tiver senha

# ==========================================
# 3. INTERFACE DE USUÁRIO (A Tela em si)
# ==========================================
st.title("📊 Dashboard Financeiro Pessoal")

if st.sidebar.button("Sair (Logout)"):
    st.session_state["autenticado"] = False
    st.rerun()


caso_de_uso_resumo = montar_relatorios()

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
    col1.metric("Receita", locale.format_string("R$ %.2f", resultado['total_receita'], grouping=True))
    col2.metric("Despesa", locale.format_string("R$ %.2f", resultado['total_despesa'], grouping=True))
    col3.metric("Saldo", locale.format_string("R$ %.2f", resultado['saldo'], grouping=True))
    col4.metric("Despesa % Receita", f"{resultado['percentual_despesa']:.2f}%")
    col5.metric("Pior Categoria", f"{resultado['categoria_mais_dispendiosa']}")

    st.divider()

    # 5. GRÁFICO (O Caso de Uso pode devolver as despesas já somadas por categoria)
    st.subheader("Despesas por Categoria")
    
    # O Pandas é usado aqui APENAS para desenhar o gráfico visualmente, não para regra de negócio
    df_grafico = pd.DataFrame(resultado['gastos_por_categoria'].items(), columns=['Categoria', 'Valor'])
    st.bar_chart(df_grafico, x="Categoria", y="Valor")