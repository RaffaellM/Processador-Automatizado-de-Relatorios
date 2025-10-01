import pandas as pd
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import config

def registrar_log(mensagem, nivel='INFO'):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mensagem_formatada = f"[{timestamp}] [{nivel}] - {mensagem}\n"
    with open('log_processamento.txt', 'a', encoding='utf-8') as log_file:
        log_file.write(mensagem_formatada)

def enviar_email_resumo(total_vendas):
    # Pega as informações do arquivo config.py
    remetente = config.EMAIL_REMETENTE
    senha = config.SENHA_APP
    destinatario = config.EMAIL_DESTINATARIO
    
    # Cria a mensagem do e-mail
    assunto = f"Relatório de Vendas Processado - {datetime.now().strftime('%d/%m/%Y')}"
    corpo_html = f"""
    <html>
      <body>
        <h2>Relatório Processado com Sucesso!</h2>
        <p>Olá,</p>
        <p>O script de automação de vendas foi executado.</p>
        <p>O valor total de vendas do dia foi: <strong>R$ {total_vendas:.2f}</strong></p>
        <br>
        <p>Atenciosamente,</p>
        <p><em>Script de Automação Python</em></p>
      </body>
    </html>
    """
    
    msg = MIMEMultipart()
    msg['From'] = remetente
    msg['To'] = destinatario
    msg['Subject'] = assunto
    msg.attach(MIMEText(corpo_html, 'html'))
    
    try:
        # Conecta ao servidor SMTP do Gmail de forma segura
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(remetente, senha)
        server.sendmail(remetente, destinatario, msg.as_string())
        server.quit()
        
        log_msg = "E-mail de resumo enviado com sucesso."
        registrar_log(log_msg, nivel='SUCESSO')
        print(f"📧 {log_msg}")
        
    except Exception as e:
        log_msg = f"Falha ao enviar e-mail: {e}"
        registrar_log(log_msg, nivel='ERRO')
        print(f"❌ {log_msg}")

def processar_relatorio_vendas(caminho_arquivo):
    try:
        df = pd.read_csv(caminho_arquivo)
        total_geral = (df['Quantidade_Vendida'] * df['Valor_Unitario']).sum()

        log_msg = f"Processamento concluído. Total de vendas: R$ {total_geral:.2f}"
        registrar_log(log_msg, nivel='SUCESSO')
        print(f"✅ {log_msg}")

        # --- CHAMANDO A FUNÇÃO DE E-MAIL APÓS O SUCESSO ---
        enviar_email_resumo(total_geral)
        
    except FileNotFoundError:
        log_msg = f"Arquivo '{caminho_arquivo}' não foi encontrado."
        registrar_log(log_msg, nivel='ERRO')
        print(f"❌ {log_msg}")
        
    except Exception as e:
        log_msg = f"Ocorreu um erro inesperado: {e}"
        registrar_log(log_msg, nivel='ERRO')
        print(f"❌ {log_msg}")

if __name__ == "__main__":
    nome_do_arquivo_csv = 'vendas_diarias.csv'
    processar_relatorio_vendas(nome_do_arquivo_csv)
