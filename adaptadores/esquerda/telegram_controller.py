from flask import request, jsonify
import requests
import threading
from core.casos_de_uso.classificacao_manual_uc import ClassificacaoManualUC
from core.casos_de_uso.consultoria_uc import ConsultoriaFinanceiraUC
from core.casos_de_uso.solicitar_sincronizacao_uc import SolicitarSincronizacaoUC

class TelegramWebhookController:
    # O Controller precisa conhecer o Caso de Uso
    def __init__(self, classificacao_uc: ClassificacaoManualUC, consultoria_uc: ConsultoriaFinanceiraUC, solicitar_sincronizacao_uc: SolicitarSincronizacaoUC, bot_token: str):
        self.classificacao_uc = classificacao_uc
        self.consultoria_uc = consultoria_uc
        self.solicitar_sincronizacao_uc = solicitar_sincronizacao_uc
        self.bot_token = bot_token

    def rotear_mensagem_telegram(self, update_data: dict):
        """Roda na Thread separada para não travar o webhook"""
        
        # O Telegram envia um JSON cheio de metadados. Vamos extrair só o que importa:
        if "message" in update_data and "text" in update_data["message"]:
            mensagem_bruta = update_data["message"]["text"].strip()

            if mensagem_bruta == "/atualizar":
                self.solicitar_sincronizacao_uc.executar()
            
            else:        
                self.consultoria_uc.executar(mensagem_bruta)
            
        elif "callback_query" in update_data:
            # Pega o dado invisível que veio do botão (Ex: "cat_alimentacao_xyz123")
            dados_do_botao = update_data["callback_query"]["data"]
            chat_id = str(update_data["callback_query"]["message"]["chat"]["id"])
            
            # Aqui nós limpamos a "sujeira" do botão e mandamos pro núcleo!
            if dados_do_botao.startswith("cat_"):
                # Exemplo: Divide "cat_alimentacao_xyz123" em ["cat", "alimentacao", "xyz123"]
                partes = dados_do_botao.split("_")
                categoria_escolhida = partes[1].upper()  # "ALIMENTACAO"
                id_da_transacao = partes[2]              # "xyz123"
                
                # Como é um clique direto, não precisamos perguntar pro LLM o que o usuário quer.
                # Nós podemos chamar o Caso de Uso de classificação manual diretamente!
                
                self.classificacao_uc.atualizar_classificacao(id_da_transacao, categoria_escolhida)

            # (Opcional, mas recomendado pela documentação do Telegram)
            # Você precisa avisar o Telegram que recebeu o clique para tirar 
            # aquele ícone de "reloginho" do botão do usuário.
            callback_id = update_data["callback_query"]["id"]
            requests.post(f"https://api.telegram.org/bot{self.bot_token}/answerCallbackQuery", json={"callback_query_id": callback_id})

# ---------------------------------------------------------
# A função de registro da rota no Flask
# ---------------------------------------------------------
def registrar_rotas_telegram(app, controller: TelegramWebhookController):
    
    # O Telegram exige que o seu webhook responda rápido, por isso usamos a Thread
    @app.route('/api/webhooks/telegram', methods=['POST'])
    def handle_telegram_webhook():
        update = request.json
        
        thread = threading.Thread(
            target=controller.rotear_mensagem_telegram, 
            args=(update,)
        )
        thread.start()

        return jsonify({'ok': True}), 200