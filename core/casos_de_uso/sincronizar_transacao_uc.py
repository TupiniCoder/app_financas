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
        lista_ids_transacoes = self.planilha.listar_id_transacoes()

        print(f"Transações extraídas: {len(transacoes)}")
        if not transacoes:
            print("Nenhuma transação encontrada para sincronizar.")
            return
        
        print("Iniciando processo de classificação e sincronização...")
        for transacao in transacoes:

            if transacao.id_transacao in lista_ids_transacoes:
                print(f"Transação '{transacao.descricao}' já existe na planilha. Pulando...")
                continue  # Pula transações já existentes na planilha
            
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
                    
                else:
                    print(f"Transação '{transacao.descricao}' classificada automaticamente como '{categoria}'.")
                    # IA conseguiu classificar com sucesso!
                    transacao.classificar_despesa(categoria)
                    #Salvamos na planilha a transacao devidamente classificada!
                   
        self.planilha.salvar_transacoes(transacoes)
        print("Sincronização e salvamento concluídos com sucesso!")
    
    def iniciar_sincronizacao_forcada(self, item_id:str) -> None:
        print(f"Forçando sincronização para item_id: {item_id}")
        self.extrator.forcar_sincronizacao(item_id)
        print("Sincronização forçada iniciada. As transações serão atualizadas em breve.")



    
