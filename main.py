#Importação dos modulos
from core.portas.interfaces import IExtratorBancario, IClassificadorCategorico, IPlanilhaRepositorio, IMensageiro, IFormatadorRelatorio, IAnalisadorDeIntencao
from core.casos_de_uso.classificacao_manual_uc import ClassificacaoManualUC
from core.casos_de_uso.consultoria_uc.py import ConsultoriaUC
from core.casos_de_uso.exibir_relatorio_uc import RelatoriosUC
from core.casos_de_uso.sincronizar_transacao_uc import SincronizarTransacaoUC
from adaptadores.direita.google_sheets import GoogleSheetsAdapter
from adaptadores.direita.modelo_LLM import CategorizacaoDespesa, ConsultoriaLLM
from adaptadores.direita.pluggy_adapter import MeuPluggyAdapter
from adaptadores.direita.telegram_adapter import TelegramSenderAdapter
from adaptadores.esquerda.pluggy_controller import WebhookController , registrar_rotas_pluggy
from adaptadores.esquerda.telegram_controller import TelegramWebhookController , registrar_rotas_telegram
import os
from flask import Flask
from dotenv import load_dotenv


load_dotenv()


app = Flask(__name__)

def montar_sistema():

    # 1. INSTANTIAMOS OS ADAPTADORES (IMPLEMENTAÇÕES CONCRETAS)
    extrator_pluggy = MeuPluggyAdapter(
            client_id=os.getenv("PLUGGY_CLIENT_ID"), 
            client_secret=os.getenv("PLUGGY_CLIENT_SECRET")
        )

    repositorio_planilha = GoogleSheetsAdapter(
            credenciais_json="google_credentials.json",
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
            bot_token=os.getenv("TOKEN_TELEGRAM")
    )


    # 2. INSTANTIAMOS OS CASOS DE USO, ENTREGANDO AS DEPENDÊNCIAS
    uc_sincronizar = SincronizarTransacaoUC(
        extrator=extrator_pluggy, 
        llm=modelo_categorizador, 
        planilha=repositorio_planilha, 
        mensageiro=mensageiro_telegram

    )
    uc_classificacao_manual = ClassificacaoManualUC(
        repositorio=repositorio_planilha
    )
    uc_consultoria = ConsultoriaUC(
        consultor_ia=consultoria_llm,
        repositorio=repositorio_planilha
    )
    uc_relatorios = RelatoriosUC(
        planilha=repositorio_planilha
    )

    # 3. INSTANTIAMOS OS CONTROLLERS, ENTREGANDO OS CASOS DE USO
    controller_telegram = TelegramWebhookController(
        classificacao_uc=uc_classificacao_manual,
        consultoria_uc=uc_consultoria,
        bot_token=os.getenv("TOKEN_TELEGRAM")
    )

    controller_pluggy = WebhookController(
        caso_de_uso=uc_sincronizar
    )

    # 4. REGISTRAMOS AS ROTAS NO FLASK, ENTREGANDO OS CONTROLLERS
    registrar_rotas_pluggy(app, controller_pluggy)
    registrar_rotas_telegram(app, controller_telegram)

montar_sistema()

if __name__ == "__main__":
    porta = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=porta)


