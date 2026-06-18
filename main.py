#Importação dos modulos
import json
import os
from flask import Flask
from dotenv import load_dotenv

from core.portas.interfaces import IExtratorBancario, IPlanilhaRepositorio, IMensageiro, IFormatadorRelatorio, IGeradorInsights, ICategorizadorDespesas
from core.casos_de_uso.classificacao_manual_uc import ClassificacaoManualUC
from core.casos_de_uso.consultoria_uc import ConsultoriaFinanceiraUC
from core.casos_de_uso.exibir_relatorio_uc import RelatoriosUC
from core.casos_de_uso.solicitar_sincronizacao_uc import SolicitarSincronizacaoUC
from core.casos_de_uso.sincronizar_transacao_uc import SincronizarTransacaoUC
from adaptadores.direita.google_sheets import GoogleSheetsAdapter
from adaptadores.direita.modelo_LLM import CategorizacaoDespesa, ConsultoriaLLM
from adaptadores.direita.pluggy_adapter import MeuPluggyAdapter
from adaptadores.direita.telegram_adapter import TelegramSenderAdapter
from adaptadores.esquerda.pluggy_controller import WebhookController , registrar_rotas_pluggy
from adaptadores.esquerda.telegram_controller import TelegramWebhookController , registrar_rotas_telegram



load_dotenv()


app = Flask(__name__)

def montar_sistema():
    
    with open("google_credentials.json", "r") as arquivo_json:
        credenciais_dicionario = json.load(arquivo_json)


    # 1. INSTANTIAMOS OS ADAPTADORES (IMPLEMENTAÇÕES CONCRETAS)
    extrator_pluggy = MeuPluggyAdapter(
            client_id=os.getenv("PLUGGY_CLIENT_ID"), 
            client_secret=os.getenv("PLUGGY_CLIENT_SECRET")
        )

    repositorio_planilha = GoogleSheetsAdapter(
            credenciais_dict=credenciais_dicionario,
            nome_planilha="Finanças Pessoais"
        )
    
    modelo_categorizador = CategorizacaoDespesa(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            id_model="deepseek/deepseek-v4-flash"
    )

    consultoria_llm = ConsultoriaLLM(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            id_model="deepseek/deepseek-v4-flash"
    )

    mensageiro_telegram = TelegramSenderAdapter(
            bot_token=os.getenv("TOKEN_TELEGRAM"),
            chat_id=int(os.getenv("TELEGRAM_CHAT_ID"))
    )


    # 2. INSTANTIAMOS OS CASOS DE USO, ENTREGANDO AS DEPENDÊNCIAS
    uc_sincronizar = SincronizarTransacaoUC(
        extrator=extrator_pluggy, 
        categorizador=modelo_categorizador, 
        planilha=repositorio_planilha, 
        mensageiro=mensageiro_telegram

    )
    uc_solicitar_sincronizacao = SolicitarSincronizacaoUC(
        extrator=extrator_pluggy,
        mensageiro=mensageiro_telegram,
    )
    uc_classificacao_manual = ClassificacaoManualUC(
        planilha=repositorio_planilha
    )
    uc_consultoria = ConsultoriaFinanceiraUC(
        gerador_insights=consultoria_llm,
        planilha=repositorio_planilha,
        mensageiro=mensageiro_telegram
    )
    uc_relatorios = RelatoriosUC(
        planilha=repositorio_planilha
    )

    # 3. INSTANTIAMOS OS CONTROLLERS, ENTREGANDO OS CASOS DE USO
    controller_telegram = TelegramWebhookController(
        classificacao_uc=uc_classificacao_manual,
        consultoria_uc=uc_consultoria,
        solicitar_sincronizacao_uc=uc_solicitar_sincronizacao,
        bot_token=os.getenv("TOKEN_TELEGRAM")
    )

    controller_pluggy = WebhookController(
        caso_de_uso_sincronizacao=uc_sincronizar
    )

    # 4. REGISTRAMOS AS ROTAS NO FLASK, ENTREGANDO OS CONTROLLERS
    registrar_rotas_pluggy(app, controller_pluggy)
    registrar_rotas_telegram(app, controller_telegram)

montar_sistema()

if __name__ == "__main__":
    porta = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=porta)


