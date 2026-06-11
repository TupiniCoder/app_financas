from flask import request, jsonify
import threading

class WebhookController:
    def __init__(self, caso_de_uso_sincronizacao):
        self.caso_de_uso = caso_de_uso_sincronizacao

    def rotear_eventos_pluggy(self, event_data: dict):
        event_type = event_data.get('event')
        item_id = event_data.get('itemId')

        if event_type in ['item/created', 'item/updated' , 'transaction/created']:
            
            print(f"Evento recebido: {event_type} para item_id: {item_id}")
            # Chama o núcleo limpo
            self.caso_de_uso.executar(item_id)

# ---------------------------------------------------------
# A MÁGICA DO FLASK: Função para registrar a rota dinamicamente
# ---------------------------------------------------------
def registrar_rotas_pluggy(app, controller: WebhookController):
    """
    Essa função gruda a rota no Flask usando o Controller que foi injetado.
    """
    @app.route('/api/webhooks/pluggy', methods=['POST'])
    def handle_webhook():
        event = request.json
        
        # O Controller já existe e está pronto para ser usado aqui!
        thread = threading.Thread(
            target=controller.rotear_eventos_pluggy, 
            args=(event,)
        )
        thread.start()

        return jsonify({'received': True}), 200