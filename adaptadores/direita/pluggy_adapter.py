# adaptadores/saida/pluggy_adapter.py

import pluggy_sdk
from pluggy_sdk.api.auth_api import AuthApi
from pluggy_sdk.api.transaction_api import TransactionApi
from pluggy_sdk.api.auth_api import AuthApi
from pluggy_sdk.api.account_api import AccountApi


# Importamos a Interface e a Entidade de dentro do nosso núcleo!
from core.portas.interfaces import IExtratorBancario
from core.dominio.transacao import Transacao, NaturezaPagamento


class MeuPluggyAdapter(IExtratorBancario):
    def __init__(self, client_id: str, client_secret: str):
        # 1. Configura a URL base oficial da API da Pluggy
        self._configuration = pluggy_sdk.Configuration(
            host="https://api.pluggy.ai"
        )
        self._client_id = client_id
        self._client_secret = client_secret
        self._api_client = None

    def _get_client(self) -> pluggy_sdk.ApiClient:
        """Gerencia e injeta a sessão autenticada no cliente HTTP."""
        if self._api_client is None:
            # 1. Inicializa o cliente básico HTTP
            base_client = pluggy_sdk.ApiClient(self._configuration)
            auth_api = AuthApi(base_client)
            
            # 2. Importa o modelo de dados de autenticação do SDK
            from pluggy_sdk.models.auth_request import AuthRequest
            
            payload = AuthRequest(
                client_id=self._client_id,
                client_secret=self._client_secret
            )
            
            # 3. Realiza a autenticação
            auth_response = auth_api.auth_create(auth_request=payload)
            
            # 4. Extrai o token de acesso
            token = getattr(auth_response, 'api_key', getattr(auth_response, 'access_token', None))
            
            # 5. Instancia o cliente final
            self._api_client = pluggy_sdk.ApiClient(self._configuration)
            
            # CORREÇÃO DEFINITIVA: Injeta o token diretamente no cabeçalho exigido pela Pluggy!
            # Sem prefixo "Bearer", apenas a chave pura no "X-API-KEY"
            self._api_client.default_headers['X-API-KEY'] = token
            
        return self._api_client


    def extrair_transacoes(self, item_id: str) -> list[Transacao]:
        """Busca as transações do item listando suas contas primeiro."""
        print(f"Extraindo transações para item_id: {item_id} usando Pluggy...")
        client = self._get_client()
        
        # Passo 1: Buscar as contas vinculadas a este item_id
        account_api = AccountApi(client)
        # Ajuste o nome do parâmetro se o seu SDK exigir algo diferente (ex: item_id=item_id)
        contas_resposta = account_api.accounts_list(item_id=item_id) 
        contas = getattr(contas_resposta, 'results', [])
        
        if not contas:
            return []  # Retorna lista vazia se o item não tiver contas configuradas
            
        # Pegamos o ID da primeira conta encontrada para buscar as transações
        account_id = contas[0].id 
        
        # Passo 2: Buscar as transações utilizando o account_id obrigatório
        transactions_api = TransactionApi(client)
        resposta = transactions_api.transactions_list(account_id=account_id)
        
        # Passo B: A Tradução (O filtro de sujeira)
        transacoes_limpas = []
        
        # Um pequeno dicionário para traduzir o idioma da Pluggy para o seu Domínio
        tradutor_metodos = {
            "PIX": "Pix",
            "TRANSFER": "Transferência Bancária",
            "BOLETO": "Boleto",
            "CREDIT": "Cartão de Crédito",
            "DEBIT": "Cartão de Débito",
            "FEE": "Taxa/Tarifa"
        }
        
        for transacao_pluggy in getattr(resposta, 'results', []):
            
            # 1. Transformamos em dicionário
            try:
                dados = transacao_pluggy.model_dump(by_alias=True)
            except AttributeError:
                dados = transacao_pluggy.dict(by_alias=True)

            # 2. Extraímos os dados básicos
            valor_bruto = float(dados.get('amount', 0))
            natureza = NaturezaPagamento.RECEITA if valor_bruto > 0 else NaturezaPagamento.DESPESA
            
            # 3. Extraímos e traduzimos o Método de Pagamento
            # A Pluggy manda no campo 'type'. Se não vier nada, usamos "Desconhecido".
            tipo_pluggy = dados.get('type', 'OUTROS')
            
            # Buscamos a tradução. Se a Pluggy inventar um tipo novo amanhã, ele mantém o nome original.
            metodo_pagamento = tradutor_metodos.get(tipo_pluggy, tipo_pluggy)
            
            # 4. Instanciamos a Entidade com TODOS os argumentos obrigatórios
            nova_transacao = Transacao(
                id_transacao=dados.get('id'),
                valor=abs(valor_bruto),
                data=dados.get('date'), 
                descricao=dados.get('description', 'Sem descrição'),
                natureza=natureza,
                metodo=metodo_pagamento 
            )
        
            transacoes_limpas.append(nova_transacao)
            
        return transacoes_limpas
    
    def gerar_token_de_conexao(self, client_user_id: str) -> str:
        """Gera um Connect Token para inicializar o Widget no Front-end."""
        client = self._get_client()
        auth_api = AuthApi(client)
        
        # Criação do token utilizando a API de Autenticação do SDK
        # Você pode passar parâmetros extras do dicionário ConnectTokenOptions aqui
        response = auth_api.connect_token_create(
            options={"clientUserId": client_user_id}
        )
        return response.access_token
