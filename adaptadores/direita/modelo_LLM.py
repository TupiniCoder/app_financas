from core.portas.interfaces import IChamadaLLM
from agno.models.openrouter import OpenRouter
from agno.agent import Agent
from pydantic import BaseModel , Field
from typing import Literal

class OutputCategoria(BaseModel):
    categoria: Literal["NÃO CLASSIFICADA"] | str = Field(..., description="Categoria da despesa classificada com base na descrição fornecida, ou 'NÃO CLASSIFICADA' se não for possível classificar.")

class CategorizacaoDespesa(IChamadaLLM):
    def __init__(self, api_key: str, id_model: str):
        self.api_key = api_key
        self.model = OpenRouter
        self. id_model = id_model
    
    def categorizar_despesa(self, descricao: str) -> str:
        """Usa um modelo de linguagem para categorizar a despesa com base na descrição, retornando a categoria ou "NÃO CLASSIFICADA" se não conseguir classificar."""
        agent = Agent(
            model=self.model(
                id= self.id_model,
                api_key=self.api_key,
            ),
            
            instructions="Classifique a seguinte despesa com base na descrição, retornando apenas a categoria ou 'NÃO CLASSIFICADA' se não conseguir classificar.",
            output_schema=OutputCategoria
        )
        resposta = agent.run(descricao).content
        return resposta

    
class ConsultoriaLLM(IChamadaLLM):
       def __init__(self, api_key: str, id_model: str, repositorio: IPlanilhaRepositorio):
        self.api_key = api_key
        self.id_model = id_model
        self.repositorio = repositorio
        self.model = OpenRouter

    def gerar_insight(self, pergunta_usuario: str) -> str:
        
        # 1. CRIAMOS A TOOL (FERRAMENTA)
        # O Agno lê a docstring (texto em vermelho) para ensinar a IA quando usar isso.
        def tool_buscar_transacoes(mes: int) -> str:
            """
            Use esta ferramenta SEMPRE que precisar analisar, somar ou buscar gastos 
            do usuário referentes a um mês específico. 
            """
            # Usamos o repositório oficial da nossa arquitetura!
            transacoes = self.repositorio.acessar_dados(mes=mes)
            
            if not transacoes:
                return f"Nenhuma transação encontrada para o mês {mes}."
            
            # Formata a resposta da ferramenta para a IA ler
            texto_dados = f"Dados do mês {mes}:\n"
            for t in transacoes:
                texto_dados += f"- {t.data}: {t.descricao} | R$ {t.valor} | {t.categoria}\n"
            return texto_dados

        # 2. INSTANCIAMOS O AGENTE AGNO
        agente = Agent(
            model=self.model(
                id=self.id_model,
                api_key=self.api_key
            ),
            tools=[tool_buscar_transacoes], # Entregamos a ferramenta para a IA!
            instructions=(
                "Você é um consultor financeiro rigoroso. "
                "Se o usuário fizer perguntas sobre os gastos dele, "
                "chame a ferramenta 'tool_buscar_transacoes' para obter os dados "
                "antes de responder. Nunca invente valores."
            ),
            show_tool_calls=False # Para não sujar a resposta final com logs técnicos
        )

        # 3. EXECUTAMOS O AGENTE
        # A IA vai ler a pergunta, perceber que precisa de dados, pausar, chamar
        # a função Python, ler o retorno, e aí sim gerar a resposta final!
        resposta_final = agente.run(pergunta_usuario)
        
        return resposta_final.content