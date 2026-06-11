from core.portas.interfaces import ICategorizadorDespesas, IGeradorInsights
from agno.models.openrouter import OpenRouter
from agno.agent import Agent
from pydantic import BaseModel , Field
from typing import Literal, Callable, List

class OutputCategoria(BaseModel):
    categoria: Literal[
            "NÃO CLASSIFICADA", 
            "Padaria", 
            "Mercado", 
            "Uber", 
            "Restaurante", 
            "Material de Construção", 
            "Assinaturas", 
            "Farmacia", 
            "Dogs", 
            "Pagamentos", 
            "Despesas Fixas", 
            "Livros", 
            "Gastos na Praia"
        ] = Field(
            ..., 
            description="A categoria única e exata da despesa com base na descrição fornecida, ou 'NÃO CLASSIFICADA' se não houver correspondência."
        )
        
class CategorizacaoDespesa(ICategorizadorDespesas):
    def __init__(self, api_key: str, id_model: str):
        self.api_key = api_key
        self.model = OpenRouter
        self. id_model = id_model
    
    def categorizar_despesa(self, descricao: str) -> str:
        """Usa um modelo de linguagem para categorizar a despesa com base na descrição, retornando a categoria indicada na tool OutputCategoria ou "NÃO CLASSIFICADA" se não conseguir classificar."""
        agent = Agent(
            model=self.model(
                id= self.id_model,
                api_key=self.api_key,
            ),
            
            instructions="Classifique a seguinte despesa com base na descrição, retornando apenas a categoria ou 'NÃO CLASSIFICADA' se não conseguir classificar.",
            output_schema=OutputCategoria
        )
        resposta = agent.run(descricao).content
        resposta_categoria = resposta.categoria
        return resposta_categoria

    
class ConsultoriaLLM(IGeradorInsights):
       
        def __init__(self, api_key: str, id_model: str):
            self.api_key = api_key
            self.id_model = id_model
            self.model = OpenRouter

        def gerar_insight(self, pergunta_usuario: str, ferramentas: list[Callable]) -> str:
            agente = Agent(
                model=self.model(
                    id=self.id_model,
                    api_key=self.api_key
                ),
                tools=ferramentas, # Entregamos a ferramenta para a IA!
                instructions=(
                    "Você é um consultor financeiro rigoroso. "
                    "Se o usuário fizer perguntas sobre os gastos dele, "
                    "chame a ferramenta 'tool_buscar_transacoes' para obter os dados "
                    "antes de responder. Nunca invente valores."
                ),
            )

            # 3. EXECUTAMOS O AGENTE
            # A IA vai ler a pergunta, perceber que precisa de dados, pausar, chamar
            # a função Python, ler o retorno, e aí sim gerar a resposta final!
            resposta_final = agente.run(pergunta_usuario).content
            
            return resposta_final