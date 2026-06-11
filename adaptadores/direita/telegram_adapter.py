import requests
from core.portas.interfaces import IMensageiro
from core.dominio.transacao import Transacao
import os


class TelegramSenderAdapter(IMensageiro):
    def __init__(self, bot_token: str, chat_id: int):
        self.bot_token = bot_token
        # A URL padrão da API do Telegram para envio de mensagens
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        self.chat_id = chat_id  # Você pode configurar isso no .env para flexibilidade

    def enviar_mensagem(self, texto: str) -> None:
        """Obedece o comando do Caso de Uso e dispara para o Telegram"""
        payload = {
            "chat_id": self.chat_id, 
            "text": texto
        }
        
        # Faz a chamada real para a internet
        resposta = requests.post(self.api_url, json=payload)

        
        if resposta.status_code != 200:
            print(f"Erro ao enviar Telegram: {resposta.text}")

    def solicitar_classificacao_manual(self, transacao: Transacao) -> None:
        
        print("Solicitando classificação manual para a transação com ID:", transacao.id_transacao)
        """Envia a pergunta com os botões de categorias predefinidas"""
        
        # Estrutura do Telegram: Uma lista de listas (cada lista interna é uma linha de botões)
        botoes = {
            "inline_keyboard": [
                # Linha 1
                [
                    # O "text" é o que aparece visualmente pro usuário
                    # O "callback_data" é o código invisível que volta pro servidor quando ele clica
                    {"text": "Padaria", "callback_data": f"cat_padaria_{transacao.id_transacao}"},
                    {"text": "Mercado", "callback_data": f"cat_mercado_{transacao.id_transacao}"},
                    {"text": "Uber", "callback_data": f"cat_uber_{transacao.id_transacao}"},
                    {"text": "Restaurante", "callback_data": f"cat_restaurante_{transacao.id_transacao}"},
                ],
                # Linha 2
                [
                    {"text": "Material de Construção", "callback_data": f"cat_construcao_{transacao.id_transacao}"},
                    {"text": "Assinaturas", "callback_data": f"cat_assinaturas_{transacao.id_transacao}"},
                    {"text": "Farmacia", "callback_data": f"cat_farmacia_{transacao.id_transacao}"},
                    {"text": "Dogs", "callback_data": f"cat_dogs_{transacao.id_transacao}"},

                ],
                # Linha 3
                [
                    {"text": "Pagamentos", "callback_data": f"cat_pagamentos_{transacao.id_transacao}"},
                    {"text": "Despesas Fixas", "callback_data": f"cat_fixas_{transacao.id_transacao}"},
                    {"text": "Livros", "callback_data": f"cat_livros_{transacao.id_transacao}"},
                    {"text": "Gastos na Praia", "callback_data": f"cat_praia_{transacao.id_transacao}"},
                ],
            ]
        }

        payload = {
            "chat_id": self.chat_id, 
            "text": f"A IA não conseguiu classificar essa despesa! Por favor, classifique a seguinte transação:\nDescrição: {transacao.descricao}\nValor: {transacao.valor}\nData: {transacao.data.strftime('%d/%m/%Y')}",
            "reply_markup": botoes 
        }
        
        requests.post(self.api_url, json=payload)
        