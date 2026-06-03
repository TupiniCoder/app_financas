from core.interfaces import IPlanilhaRepositorio, IChamadaLLM

class ConsultoriaFinanceiraUC:
    def __init__(self, repositorio: IPlanilhaRepositorio, consultor_ia: IChamadaLLM):
        self.repositorio = repositorio
        self.consultor_ia = consultor_ia
    
    def executar(self, pergunta_usuario: str):
        # O Caso de Uso simplesmente repassa a missão para o Agente Autônomo
        resposta_consultoria = self.consultor_ia.gerar_insight(pergunta_usuario)
        
        return resposta_consultoria
