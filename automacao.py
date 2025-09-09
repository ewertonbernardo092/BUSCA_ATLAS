import pandas as pd
import os
import glob
import time
import sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pyautogui

def converter_xls_html_para_parquet(xls_filepath, parquet_filepath):
    """
    Converte um arquivo XLS para Parquet.
    """
    try:
        # Pula as primeiras 3 linhas do XLS, que geralmente contêm cabeçalhos HTML
        tabelas = pd.read_html(xls_filepath)

        if not tabelas:
            print(f"❌ Nenhuma tabela encontrada no arquivo '{xls_filepath}'.")
            return None

        # Assumimos que a tabela principal é a primeira encontrada (índice 0).
        df = tabelas[0]

        # Salva o DataFrame como um arquivo Parquet
        df.to_parquet(parquet_filepath)
        print(f"✅ Arquivo Parquet gerado com sucesso em: {parquet_filepath}")
        return parquet_filepath
    except Exception as e:
        print(f"❌ Erro na conversão para Parquet: {e}")
        return None

def ler_arquivo_parquet(parquet_filepath):
    """
    Lê o arquivo Parquet e retorna o DataFrame.
    """
    try:
        df = pd.read_parquet(parquet_filepath)
        return df
    except Exception as e:
        print(f"❌ Erro na leitura do arquivo Parquet: {e}")
        return None

def inicializar_navegador(login_user, senha_user):
    """
    Inicia o navegador e faz o login uma única vez.
    Retorna o driver para que ele possa ser reutilizado.
    """
    print("\n--- Parte 1: Automação Web ---")
    print("Iniciando o navegador e fazendo o login.")
    driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 45)
    
    try:
        driver.maximize_window()
        url_inicial = "https://www.atlas.netservicos.com.br/nethome/"
        driver.get(url_inicial)
        
        # Espera o redirecionamento e preenche os dados de login da Claro
        wait.until(EC.url_to_be("https://portalapps.claro.com.br/logon/LogonPoint/tmindex.html"))
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[id='login']"))).send_keys(login_user)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[id='passwd']"))).send_keys(senha_user)
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "a[id='loginBtn']"))).click()
        wait.until(EC.url_to_be(url_inicial))
        
        time.sleep(1)

        # INSERIR LOGIN
        pyautogui.moveTo(947, 430)
        pyautogui.click()
        pyautogui.write(login_user)
        time.sleep(1)
        
        # INSERIR SENHA
        pyautogui.moveTo(947, 462)
        pyautogui.click()
        pyautogui.write(senha_user)
        time.sleep(1)
        
        # CLICAR EM CONFIRMAR
        pyautogui.moveTo(897, 538)
        pyautogui.click()
        time.sleep(2)
        
        # Sequência de cliques para gerar o relatório
        # Obs: É altamente recomendado substituir PyAutoGUI por métodos do Selenium
        # baseados em IDs, classes ou XPaths, pois as coordenadas de tela são 
        # inconsistentes entre diferentes resoluções e monitores.

        pyautogui.click(x=58, y=300)  # EQUIPAMENTOS
        time.sleep(1)
        pyautogui.click(x=64, y=480)  # EQUIPAMENTOS\RELATORIOS
        time.sleep(1)
        pyautogui.click(x=280, y=500) # EQUIPAMENTOS\RELATORIOS\EQUIPAMENTOS
        time.sleep(1)
        pyautogui.click(x=227, y=370) # EQUIPAMENTOS\RELATORIOS\EQUIPAMENTOS\POR EQUIPAMENTOS
        time.sleep(1)
        pyautogui.click(x=1044, y=647) # LIMPAR
        
        return driver
    except Exception as e:
        print(f"❌ Ocorreu um erro no login inicial: {e}")
        driver.quit()
        return None

def buscar_serial_no_atlas(driver, serial):
    """
    Realiza a busca de um único serial com o navegador já aberto.
    """
    downloads_path = os.path.join(os.path.expanduser('~'), 'Downloads')
    xls_filename_prefix = "NAtlas_Relatorio_Posicao_Equipamento_*"
    parquet_filename = "NAtlas_Relatorio_Posicao_Equipamento.parquet"

    print(f"\n--- Buscando serial '{serial}' no Atlas... ---")
    try:
        # Verifica se o driver está ativo
        if not driver:
            print("❌ Erro: O navegador não está inicializado.")
            return None

        # Essa outra parte vai ser executada quando o serial for escaneado
        pyautogui.click(x=1044, y=647) # LIMPAR
        #time.sleep(1)
        pyautogui.click(x=720, y=460) # INSERIR SERIAIS
        pyautogui.write(serial)
        #time.sleep(1)
        pyautogui.click(x=760, y=618) # SELECIONAR EXCEL
        #time.sleep(1)
        pyautogui.click(x=901, y=647) # GERAR RELATORIO
        time.sleep(1)  # Espera para o download começar
        pyautogui.click(x=1044, y=647) # LIMPAR após gerar o relatório
        time.sleep(1)

        # Processamento e limpeza de arquivos
        search_pattern = os.path.join(downloads_path, xls_filename_prefix + ".xls")
        list_of_files = glob.glob(search_pattern)
        if not list_of_files:
            print("❌ Erro: Nenhum arquivo de relatório foi encontrado.")
            return None

        latest_file = max(list_of_files, key=os.path.getctime)
        print(f"✅ Arquivo XLS encontrado: {os.path.basename(latest_file)}")

        parquet_filepath = os.path.join(downloads_path, parquet_filename)
        converted_file = converter_xls_html_para_parquet(latest_file, parquet_filepath)

        if converted_file:
            df_retornado = ler_arquivo_parquet(converted_file)
            
            # Exclui os arquivos .xls e .parquet
            os.remove(latest_file)
            os.remove(parquet_filepath)

            print(f"✅ Busca para serial '{serial}' concluída com sucesso.")
            return df_retornado
        else:
            return None

    except Exception as e:
        print(f"\n❌ Ocorreu um erro na busca do serial '{serial}': {e}")
        return None

def fechar_navegador(driver):
    """Fecha o navegador."""
    if driver:
        print("\n--- Fechando o navegador ---")
        driver.quit()