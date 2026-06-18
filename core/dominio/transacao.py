from enum import Enum
from datetime import date
import locale

class NaturezaPagamento(str, Enum):
    RECEITA = "RECEITA"
    DESPESA = "DESPESA"

class Transacao:
    def __init__(self, id_transacao: str , valor: float, natureza: NaturezaPagamento, metodo: str, data: date, descricao: str , categoria: str = "NÃO CLASSIFICADA"):

        if valor <= 0:
            raise ValueError("O valor da transação DEVE ser maior que zero!")
        
        
        self.id_transacao = id_transacao
        self.valor = valor
        self.natureza = natureza
        self.metodo = metodo
        self.data = data
        self.descricao = descricao
        self.categoria = categoria
        
        #DEFINIMOS UM VALOR PADRAO PARA O CAMPO "CATEGORIA" COMO SENDO "NÃO CLASSIFICADA"


        #COMPORTAMENTOS DA CLASSE "TRANSACAO"

    def classificar_despesa(self, nova_categoria:str):
        if not nova_categoria:
            raise ValueError("A categoria não pode ser vazia")
        self.categoria = nova_categoria.upper()
    

    def precisa_classificacao_manual(self) -> bool:
        """Verifica se o sistema precisa chamar o usuario"""
        if self.categoria == "NÃO CLASSIFICADA":
            return True
        else: 
            return False
        
    def __str__(self):
        return f"{self.data} | {self.descricao} | R$ {self.valor} | {self.categoria} | {self.natureza} | {self.metodo}"