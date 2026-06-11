from core.dominio.transacao import Transacao
from core.portas.interfaces import IExtratorBancario, ICategorizadorDespesas , IPlanilhaRepositorio, IMensageiro

class SincronizarTransacaoUC:
    def __init__(self, extrator: IExtratorBancario, categorizador: ICategorizadorDespesas, planilha: IPlanilhaRepositorio, mensageiro: IMensageiro):
        self.extrator = extrator
        self.categorizador = categorizador
        self.planilha = planilha
        self.mensageiro = mensageiro
        

    def executar(self, item_id: str) -> None:
        print(f"Iniciando sincronização para item_id: {item_id}")
        transacoes = self.extrator.extrair_transacoes(item_id)

        print(f"Transações extraídas: {len(transacoes)}")
        if not transacoes:
            print("Nenhuma transação encontrada para sincronizar.")
            return
        
        print("Iniciando processo de classificação e sincronização...")
        for transacao in transacoes:
            print(transacao.natureza)
            if transacao.natureza == "DESPESA":
                print(f"Classificando transação '{transacao.descricao}' com valor R$ {transacao.valor}...")
                #Primeiro tentamos classificar a despesa usando a IA
                categoria = self.categorizador.categorizar_despesa(transacao.descricao)
                print(f"Categoria sugerida pela IA: {categoria}")
                if categoria == "NÃO CLASSIFICADA":
                    print(f"IA não conseguiu classificar a transação '{transacao.descricao}'. Solicitando classificação manual...")
                    #Tenta classificar manualmente, solicitando ao usuário
                    self.mensageiro.solicitar_classificacao_manual(transacao)
                    print(f"Transação '{transacao.descricao}' aguardando classificação manual.")
                    #Salva na planilha como "NAO CLASSIFICADA" para evitar esperar a resposta do usuario
                    self.planilha.salvar_transacoes(transacoes)
                else:
                    print(f"Transação '{transacao.descricao}' classificada automaticamente como '{categoria}'.")
                    # IA conseguiu classificar com sucesso!
                    transacao.classificar_despesa(categoria)
                    #Salvamos na planilha a transacao devidamente classificada!
                    self.planilha.salvar_transacoes(transacoes)



    
