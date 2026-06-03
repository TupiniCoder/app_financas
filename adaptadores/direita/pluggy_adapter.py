# adaptadores/saida/pluggy_adapter.py

from pluggy_sdk import PluggyClient
# Importamos a Interface e a Entidade de dentro do nosso núcleo!
from core.portas.interfaces import IExtratorBancario
from core.dominio.transacao import Transacao, TipoTransacao

# 1. A HERANÇA: Declaramos que este adaptador assina o contrato IExtratorBancario
class MeuPluggyAdapter(IExtratorBancario):
    def __init__(self, client_id: str, client_secret: str):
        self.sdk_client = PluggyClient(client_id, client_secret)

    # 2. A OBRIGAÇÃO: Implementamos o método exato que a interface exigiu
    def extrair_transacoes(self, item_id: str) -> list[Transacao]:
        
        # Passo A: Buscar a sujeira (o JSON da internet)
        # Aqui você usa a lógica real da Pluggy para pegar os dados
        resposta_bruta = self.sdk_client.get_transactions(item_id)
        
        # Passo B: A Tradução (O filtro de sujeira)
        transacoes_limpas = []
        for transacao_pluggy in resposta_bruta.get('results', []):
            
            # Convertemos o JSON da Pluggy na nossa Entidade puríssima
            tipo = TipoTransacao.RECEITA if transacao_pluggy['amount'] > 0 else TipoTransacao.DESPESA
            
            nova_transacao = Transacao(
                id_transacao=transacao_pluggy['id'],
                valor=abs(transacao_pluggy['amount']),
                data=transacao_pluggy['date'],
                descricao=transacao_pluggy['description'],
                tipo=tipo
            )
            transacoes_limpas.append(nova_transacao)
            
        # Passo C: Devolvemos apenas Entidades para o Caso de Uso
        return transacoes_limpas

    # -------------------------------------------------------------
    # E as outras funções, como gerar_token_de_conexao?
    # -------------------------------------------------------------
    def gerar_token_de_conexao(self, client_user_id: str) -> str:
        connect_token = self.sdk_client.create_connect_token(client_user_id)
        return connect_token.access_token