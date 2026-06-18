import time
from core.portas.interfaces import IExtratorBancario, IMensageiro

class SolicitarSincronizacaoUC:
    def __init__(self, extrator: IExtratorBancario, mensageiro: IMensageiro):
        self.extrator = extrator
        self.mensageiro = mensageiro

    def executar(self): # <-- Removemos o parâmetro item_id fixo!
        self.mensageiro.enviar_mensagem("⏳ Localizando suas contas e solicitando atualização em massa...")
        
        # 1. Busca todos os IDs conectados à sua chave
        lista_de_ids = self.extrator.listar_item_ids()
        
        if not lista_de_ids:
            self.mensageiro.enviar_mensagem("❌ Nenhuma conta bancária ativa foi encontrada para atualização.")
            return

        self.mensageiro.enviar_mensagem(f"🔄 Encontradas {len(lista_de_ids)} contas. Iniciando sincronização...")
        
        contagem_sucesso = 0
        
        # 2. Varre a lista forçando a atualização de cada banco
        for item_id in lista_de_ids:
            sucesso = self.extrator.forcar_sincronizacao(item_id)
            if sucesso:
                contagem_sucesso += 1
            
            # Pausa de meio segundo para respeitar o limite de taxa (Rate Limit) da API
            time.sleep(0.5)
        
        # 3. Retorno consolidado para o usuário do Telegram
        if contagem_sucesso == 0:
            self.mensageiro.enviar_mensagem("❌ Falha ao atualizar as contas. Verifique o painel da Pluggy.")
        else:
            self.mensageiro.enviar_mensagem(
                f"✅ Feito! comando enviado para {contagem_sucesso} de {len(lista_de_ids)} contas.\n"
                f"Assim que os bancos responderem, os novos gastos vão aparecer aqui automaticamente!"
            )