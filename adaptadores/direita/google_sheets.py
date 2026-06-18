from core.portas.interfaces import IPlanilhaRepositorio
from core.dominio.transacao import Transacao
import gspread
from datetime import date


class GoogleSheetsAdapter(IPlanilhaRepositorio):
    def __init__(self, credenciais_dict: dict, nome_planilha: str):
        # Autenticar e acessar a planilha
        self.gc = gspread.service_account_from_dict(info=credenciais_dict)
        self.sh = self.gc.open(nome_planilha)
        self.worksheet = self.sh.sheet1

    def salvar_transacoes(self, transacoes: list) -> None:
        
        # Preparar os dados para inserção
        dados_para_inserir = []

        
        for transacao in transacoes:
            if hasattr(transacao.data, 'strftime'):
                # Formato brasileiro padrão: Dia/Mês/Ano
                data_em_texto = transacao.data.strftime("%d/%m/%Y")
            else:
                # Se por algum motivo já for string, apenas garante que não vai quebrar
                data_em_texto = str(transacao.data)
        

            dados_para_inserir.append([
                transacao.id_transacao,
                data_em_texto,
                transacao.descricao,
                transacao.valor,
                transacao.categoria,
                transacao.natureza,
                transacao.metodo
            ])

        # Inserir os dados na planilha
        self.worksheet.insert_rows(dados_para_inserir, row=2)

    def atualizar_categoria(self, id_transacao: str, nova_categoria: str) -> None:
        # Encontrar a linha da transação e atualizar a categoria
        dados = self.worksheet.get_all_records()
        for i, linha in enumerate(dados, start=2):  # Começa a contar a partir da linha 2
            if linha['id_transacao'] == id_transacao:
                self.worksheet.update_cell(i, 5, nova_categoria)  # Atualiza a categoria na coluna 5
                break


    
    def acessar_dados(self, mes: int) -> list:
        
        # Ler os dados da planilha
        dados = self.worksheet.get_all_records()

        # Filtrar as transações pelo mês
        transacoes_filtradas = []
        for linha in dados:
           
            mes_da_linha = int(linha['data'].split('/')[1])

            if mes_da_linha == mes:
                transacao = Transacao(
                    id_transacao=linha['id_transacao'],
                    data=date.strptime(linha['data'], "%d/%m/%Y"),
                    descricao=linha['descricao'],
                    valor=float(linha['valor']),
                    natureza=linha['natureza'],
                    categoria=linha['categoria'],
                    metodo=linha['metodo']
                )
                transacoes_filtradas.append(transacao)

        return transacoes_filtradas
    
    def listar_id_transacoes(self) -> list[str]:
        
        dados = self.worksheet.get_all_records()
        return [linha['id_transacao'] for linha in dados]

