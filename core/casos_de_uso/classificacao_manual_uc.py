from core.dominio.transacao import Transacao
from core.portas.interfaces import IPlanilhaRepositorio


class ClassificacaoManualUC:
    def __init__(self, planilha:IPlanilhaRepositorio):
        self.planilha = planilha

    def atualizar_classificacao(self, id_transacao: str, nova_categoria: str):
        """Permite ao usuário atualizar a classificação de uma transação, alterando a categoria da transação para a nova categoria fornecida."""
        self.planilha.atualizar_categoria(id_transacao, nova_categoria)
