from abc import ABC, abstractmethod
from core.dominio.transacao import Transacao
from typing import Callable


class IExtratorBancario(ABC):
    @abstractmethod
    def extrair_transacoes(self, item_id: str) -> list[Transacao]:
        pass

    @abstractmethod
    def gerar_token_de_conexao(self, client_user_id: str) -> str:
        pass

    @abstractmethod
    def forcar_sincronizacao(self, item_id: str) -> None:
        pass
    
    @abstractmethod
    def listar_item_ids(self) -> list[str]:
        pass


class ICategorizadorDespesas(ABC):
    @abstractmethod
    def categorizar_despesa(self, descricao: str) -> str:
        """Deve retornar a categoria da despesa com base na descrição OU retornar "NÃO CLASSIFICADA" se não conseguir classificar"""
        pass

class IGeradorInsights(ABC):
    @abstractmethod
    def gerar_insight(self, pergunta_usuario: str, ferramentas: list[Callable]) -> str:
        """Envia os dados e a pergunta para a LLM e retorna o conselho em texto"""
        pass

class IPlanilhaRepositorio(ABC):
    @abstractmethod
    def salvar_transacoes(self, transacoes: list[Transacao]) -> None:
        pass

    @abstractmethod
    def atualizar_categoria(self, transacao:list, nova_categoria:str) -> None:
        pass

    @abstractmethod
    def acessar_dados(self, mes: int) -> list[Transacao]:
        """Deve acessar os dados financeiros do usuário e retornar uma lista de transações"""
        pass

    @abstractmethod
    def listar_id_transacoes(self) -> list[str]:
        """Deve retornar uma lista de IDs de todas as transações armazenadas"""
        pass

class IMensageiro(ABC):
    @abstractmethod
    def solicitar_classificacao_manual(self, transacao: Transacao) -> str:
        """Deve solicitar ao usuário a classificação manual da transação e retornar a categoria escolhida"""
        pass
    
    def enviar_mensagem(self, texto:str) -> None:
        pass
        
class IFormatadorRelatorio(ABC):
    @abstractmethod
    def formatar_relatorio(self, resumo) -> str:
        """Usa um modelo de linguagem para formatar a resposta para uma linguagem mais natural ao usuario"""
        pass

