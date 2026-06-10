from core.dominio.transacao import Transacao
from core.portas.interfaces import IExtratorBancario, ICategorizadorDespesas , IPlanilhaRepositorio, IMensageiro

class SincronizarTransacaoUC:
    def __init__(self, extrator: IExtratorBancario, categorizador: ICategorizadorDespesas, planilha: IPlanilhaRepositorio, mensageiro: IMensageiro):
        self.extrator = extrator
        self.categorizador = categorizador
        self.planilha = planilha
        self.mensageiro = mensageiro

    def executar(self, item_id: str) -> None:
        transacoes = self.extrator.extrair_transacoes(item_id)

        if not transacoes:
            print("Nenhuma transação encontrada para sincronizar.")
            return
        
        for transacao in transacoes:
            if transacao.natureza == "DESPESA":
                #Primeiro tentamos classificar a despesa usando a IA
                categoria = self.categorizador.categorizar_despesa(transacao.descricao)
                if categoria == "NÃO CLASSIFICADA":
                    #Tenta classificar manualmente, solicitando ao usuário
                    categoria_manual = self.mensageiro.solicitar_classificacao_manual(transacao.id_transacao)
                    #Salva na planilha como "NAO CLASSIFICADA" para evitar esperar a resposta do usuario
                    self.planilha.salvar_transacoes(transacoes)
                else:
                    # IA conseguiu classificar com sucesso!
                    transacao.classificar_despesa(categoria)
                    #Salvamos na planilha a transacao devidamente classificada!
                    self.planilha.salvar_transacoes(transacoes)



    
