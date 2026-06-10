from core.portas.interfaces import IPlanilhaRepositorio, IGeradorInsights

class ConsultoriaFinanceiraUC:
    def __init__(self, planilha: IPlanilhaRepositorio, gerador_insights: IGeradorInsights):
        self.planilha = planilha
        self.gerador_insights = gerador_insights

    def executar(self, pergunta_usuario: str):
        
        def tool_buscar_transacoes(mes: int) -> str:
            """
            Use esta ferramenta SEMPRE que precisar analisar, somar ou buscar gastos 
            do usuário referentes a um mês específico. 
            """
            # Usamos o repositório oficial da nossa arquitetura!
            transacoes = self.planilha.acessar_dados(mes=mes)
            
            if not transacoes:
                return f"Nenhuma transação encontrada para o mês {mes}."
            
            # Formata a resposta da ferramenta para a IA ler
            texto_dados = f"Dados do mês {mes}:\n"
            for t in transacoes:
                texto_dados += f"- {t.data}: {t.descricao} | R$ {t.valor} | {t.categoria}\n"
            return texto_dados


        resposta_consultoria = self.gerador_insights.gerar_insight(pergunta_usuario, ferramentas=[tool_buscar_transacoes])
        
        return resposta_consultoria
