# adaptadores/saida/pluggy_adapter.py

import os
import requests
import datetime
import pluggy_sdk
from pluggy_sdk.api.auth_api import AuthApi
from pluggy_sdk.api.transaction_api import TransactionApi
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
        # Calculamos a data de 3 dias atrás para limitar a extração apenas às transações recentes (ajuste conforme necessário)
        data_limite = (datetime.datetime.now() - datetime.timedelta(days=3)).strftime("%Y-%m-%d")
        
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
        resposta = transactions_api.transactions_list(account_id=account_id, var_from=data_limite)
        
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


    def listar_item_ids(self) -> list[str]:
        """
        Recupera os IDs dos bancos diretamente das variáveis de ambiente.
        """
        # Puxa a string completa do .env (ex: "id1,id2,id3")
        ids_brutos = os.getenv("PLUGGY_ITEM_IDS", "")
        
        if not ids_brutos:
            print("Nenhum banco configurado na variável PLUGGY_ITEM_IDS do .env.")
            return []
            
        lista_de_ids = [item_id.strip() for item_id in ids_brutos.split(",") if item_id.strip()]
        
        print(f"Sucesso! Lidos {len(lista_de_ids)} bancos do cofre de ambiente.")
        return lista_de_ids

    def forcar_sincronizacao(self, item_id: str) -> None:

        try:
            # 1. Garantimos um Token novo exclusivo para este disparo
            url_auth = "https://api.pluggy.ai/auth"
            payload_auth = {
                "clientId": self._client_id,
                "clientSecret": self._client_secret
            }
            
            resposta_auth = requests.post(url_auth, json=payload_auth)
            
            if resposta_auth.status_code != 200:
                print(f"❌ Erro de Auth ao tentar forçar sincronização: {resposta_auth.text}")
                return False
                
            token_fresco = resposta_auth.json().get("apiKey")
            
            # 2. Agora sim, batemos no endpoint FORCE correto!
            url_force = f"https://api.pluggy.ai/items/{item_id}/force"
            headers = {
                "X-API-KEY": token_fresco,
                "accept": "application/json"
            }
            
            # POST na rota de force avisa: "Puxe as transações de hoje agora!"
            resposta_force = requests.post(url_force, headers=headers)
            
            # 200 = OK, 202 = Accepted (Processando em background)
            if resposta_force.status_code in [200, 202]:
                print(f"✅ Pedido de sincronização forçada enviado com sucesso (Item: {item_id})")
                return True
            else:
                print(f"❌ Falha ao forçar Pluggy (Item {item_id}): {resposta_force.text}")
                return False
                
        except Exception as e:
            print(f"❌ Erro crítico no código de forçar atualização: {e}")
            return False