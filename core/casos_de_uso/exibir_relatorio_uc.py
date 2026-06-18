from core.dominio.resumofinanceiro import ResumoFinanceiro
from core.portas.interfaces import IPlanilhaRepositorio

class RelatoriosUC:
    def __init__(self, planilha: IPlanilhaRepositorio):
        self.planilha = planilha

    def exibir_relatorio(self, mes: int, ano: int) -> dict:
        """Exibe um relatório financeiro para o mês e ano especificados, incluindo total de receitas, despesas, saldo, percentual de despesas em relação às receitas e a categoria mais dispendiosa."""

        transacao = self.planilha.acessar_dados(mes)
        if not transacao:
            return {} # Retorna vazio se não tiver nada
        
        resumo = ResumoFinanceiro(transacao=transacao, mes=mes, ano=ano)

        total_receita = resumo.calcular_total_receita()
        total_despesa = resumo.calcular_despesa_mensal()
        saldo = resumo.calcular_saldo()
        percentual_despesa = resumo.percentual_despesa_receita()
        categoria_mais_dispendiosa = resumo.categoria_mais_dispendiosa()
        gastos_por_categoria = resumo.gastos_por_categoria()

        return {
            "total_receita": total_receita,
            "total_despesa": total_despesa,
            "saldo": saldo,
            "percentual_despesa": percentual_despesa,
            "categoria_mais_dispendiosa": categoria_mais_dispendiosa,
            "gastos_por_categoria": gastos_por_categoria
        }

    
