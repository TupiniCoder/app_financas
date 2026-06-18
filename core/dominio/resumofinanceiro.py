from core.dominio.transacao import Transacao, NaturezaPagamento


class ResumoFinanceiro:
    def __init__(self, transacao: list[Transacao] , mes:int , ano:int):
        self.mes = mes
        self.ano = ano
        self.transacao = transacao

    def calcular_total_receita(self) -> float:
        """Calcula o total de receitas para o mês e ano atual."""
        
        total = 0.0

        for t in self.transacao:
            if t.natureza == "RECEITA" and t.data.month == self.mes and t.data.year == self.ano:
                total += t.valor
        return total
    
    def calcular_despesa_mensal(self) -> float:
        """Calcula o total de despesas para o mês e ano atual."""
    
        total = 0.0

        for t in self.transacao:
            if t.natureza == "DESPESA" and t.data.month == self.mes and t.data.year == self.ano:
                total += t.valor
        return total

    
    def calcular_saldo(self) -> float:
        """Calcula o saldo para o mês e ano atual, subtraindo as despesas das receitas."""
        total_receita = self.calcular_total_receita()
        total_despesa = self.calcular_despesa_mensal()
        return total_receita - total_despesa
    
    def percentual_despesa_receita(self) -> float:
        """Calcula o percentual de despesas em relação às receitas para o mês e ano atual. Retorna 0 se a receita for zero para evitar divisão por zero."""
        total_receita = self.calcular_total_receita()
        total_despesa = self.calcular_despesa_mensal()

        if total_receita == 0:
            return 0.0
        
        return (total_despesa / total_receita) * 100


    def categoria_mais_dispendiosa(self) -> str:
        """Retorna a categoria com a maior despesa no mês. Se não houver despesas, retorna 'SEM GASTOS'."""
        despesa_por_categoria = {}

        for t in self.transacao:
            if t.natureza == NaturezaPagamento.DESPESA:
                despesa_por_categoria[t.categoria] = despesa_por_categoria.get(t.categoria , 0) + t.valor
            
        if not despesa_por_categoria:
            return "SEM GASTOS"
        
        return max(despesa_por_categoria , key=despesa_por_categoria.get)
    
    def gastos_por_categoria(self) -> dict:
        """Retorna um dicionário onde as chaves são as categorias de despesas e os valores são os totais gastos em cada categoria para o mês e ano atual."""
        despesa_por_categoria = {}

        for t in self.transacao:
            if t.natureza == NaturezaPagamento.DESPESA and t.data.month == self.mes and t.data.year == self.ano:
                despesa_por_categoria[t.categoria] = despesa_por_categoria.get(t.categoria , 0) + t.valor

        if not despesa_por_categoria:
            return {"SEM GASTOS": 0.0}
        
        return despesa_por_categoria

    def despesa_por_dia(self) -> dict:
        """Retorna um dicionário onde as chaves são os dias do mês e os valores são as despesas totais para cada dia."""
        despesa_diaria = {}

        for t in self.transacao:
            if t.natureza == NaturezaPagamento.DESPESA and t.data.month == self.mes and t.data.year == self.ano:
                dia = t.data.day
                despesa_diaria[dia] = despesa_diaria.get(dia , 0) + t.valor

        if not despesa_diaria:
            return {"DESPESA": 0.0}
        
        return despesa_diaria

    



    

