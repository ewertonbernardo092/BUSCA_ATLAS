import pandas as pd
import time
import tkinter as tk
from tkinter import messagebox, ttk
import os
import sys

# Define a largura e altura da janela
largura_janela = 600
altura_janela = 700

# Adiciona o diretório atual ao PATH para encontrar o módulo automacao
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from automacao import inicializar_navegador, buscar_serial_no_atlas, fechar_navegador

# --- Variáveis Globais ---
resultados_salvos = []
contador_label = None
driver = None  # Variável global para armazenar a instância do navegador
status_label = None # Adiciona a variável global para o rótulo de status
login_user = "z586266"  # <-- Substitua pelo seu login
senha_user = "tN@V8DbVPZLV"  # <-- Substitua pela sua senha

# --- Funções Auxiliares ---
def centralizar_janela(janela, largura_janela, altura_janela):
    """Calcula e define a posição da janela para que ela fique centralizada na tela."""
    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()
    x_pos = (largura_tela // 2) - (largura_janela // 2)
    y_pos = (altura_tela // 2) - (altura_janela // 2)
    janela.geometry(f"{largura_janela}x{altura_janela}+{x_pos}+{y_pos}")

def atualizar_status(mensagem):
    """Atualiza o texto na barra de status."""
    global status_label
    if status_label:
        status_label.config(text=mensagem)

def limpar_tela_resultados():
    for widget in frame_resultados.winfo_children():
        widget.destroy()

# --- Fase 1: Inicialização do Sistema (ocorre uma única vez) ---
def iniciar_automacao():
    """Tenta inicializar o navegador e faz o login."""
    global driver
    try:
        atualizar_status("Conectando ao Atlas...")
        root.update()
        driver = inicializar_navegador(login_user, senha_user)
        if driver:
            atualizar_status("Automação iniciada com sucesso. Pronto para bipar.")
            messagebox.showinfo("Automação", "Automação iniciada com sucesso. Pronto para bipar.")
        else:
            atualizar_status("Erro: Não foi possível iniciar a automação.")
            messagebox.showerror("Erro de Automação", "Não foi possível iniciar a automação. Verifique o console para mais detalhes.")
            root.destroy()
    except Exception as e:
        atualizar_status(f"Erro: Ocorreu um erro ao iniciar a automação: {e}")
        messagebox.showerror("Erro de Inicialização", f"Ocorreu um erro ao iniciar a automação: {e}")
        root.destroy()

# --- Fase 2: Funções da Interface Gráfica com Tkinter ---
def on_serial_scanned(event):
    global resultados_salvos, contador_label, driver
    serial_scaneado = entry_serial.get().strip()
    entry_serial.delete(0, tk.END)
    
    if not serial_scaneado:
        atualizar_status("Aguardando serial...")
        return

    # Move a janela para o segundo plano antes de iniciar a busca
    root.lower()
    
    atualizar_status(f"Buscando serial '{serial_scaneado}'...")
    info = buscar_serial_no_atlas(driver, serial_scaneado)
    
    # Centraliza e move a janela para o primeiro plano após a busca
    centralizar_janela(root, largura_janela, altura_janela)
    root.lift()
    root.attributes('-topmost', True)
    root.after_idle(root.attributes, '-topmost', False)
    root.focus_force()

    limpar_tela_resultados()

    if info is not None and not info.empty:
        info_dict = info.iloc[0].to_dict()
        resultados_salvos.append(info_dict)
        contador_label.config(text=f'Seriais Escaneados: {len(resultados_salvos)}')
        
        row = 1
        for coluna in ['Série / Ender. Princ.', 'Tipo', 'Modelo', 'Material SAP', 'Estado', 'Local', 'Tipo Local', 'Operação','Empresa Material','Tipo Mercadoria','Data da Alteração','Responsável']:
            valor = info_dict.get(coluna, 'N/A')
            nome_display = coluna.replace('_', ' ').title()
            
            ttk.Label(frame_resultados, text=f"{nome_display}:", font=('Arial', 10, 'bold')).grid(row=row, column=0, sticky='w', padx=5, pady=2)
            ttk.Label(frame_resultados, text=valor, font=('Arial', 10)).grid(row=row, column=1, sticky='w', padx=5, pady=2)
            row += 1
        atualizar_status(f"Serial '{serial_scaneado}' encontrado.")
    else:
        resultados_salvos.append({'Série / Ender. Princ.': serial_scaneado, 'STATUS': 'Serial não encontrado'})
        contador_label.config(text=f'Seriais Escaneados: {len(resultados_salvos)}')
        ttk.Label(frame_resultados, text=f"Serial '{serial_scaneado}' não encontrado.", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, sticky='w', padx=5, pady=10)
        atualizar_status(f"Serial '{serial_scaneado}' não encontrado.")
    
    entry_serial.focus_set()

def finalizar_lote():
    global resultados_salvos, contador_label
    if not resultados_salvos:
        messagebox.showwarning("Aviso", "Nenhum serial foi escaneado neste lote.")
        return
    
    atualizar_status("Salvando lote...")
    df_resultados = pd.DataFrame(resultados_salvos)
    
    diretorio_salvar = r'C:\Users\Z586266\Desktop\TRABALHOS\RELATORIO_JORGE\relatorio_seriais' #os.path.join(os.path.expanduser("~"), "relatorio_seriais")
    if not os.path.exists(diretorio_salvar):
        os.makedirs(diretorio_salvar)
        
    nome_arquivo = f'relatorio_busca_seriais_{pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    caminho_arquivo = os.path.join(diretorio_salvar, nome_arquivo)
    
    try:
        df_resultados.to_excel(caminho_arquivo, index=False)
        messagebox.showinfo("Lote Finalizado", f"Lote salvo com sucesso em:\n{caminho_arquivo}\n\nO aplicativo está pronto para um novo lote.")
        
        resultados_salvos.clear()
        limpar_tela_resultados()
        contador_label.config(text='Seriais Escaneados: 0')
        atualizar_status("Lote salvo. Pronto para o próximo lote.")
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao salvar o arquivo: {e}")
        atualizar_status(f"Erro ao salvar: {e}")

def sair_aplicativo():
    global resultados_salvos, driver
    if resultados_salvos:
        resposta = messagebox.askyesno("Confirmar Saída", "Existem resultados não salvos. Deseja sair sem salvar?")
        if resposta:
            fechar_navegador(driver)
            root.destroy()
    else:
        fechar_navegador(driver)
        root.destroy()

# --- Fase 3: Interface Gráfica principal ---
root = tk.Tk()
root.title('Sistema de Bipagem de Seriais')
root.resizable(False, False)

# Centraliza a janela na tela na inicialização
centralizar_janela(root, largura_janela, altura_janela)

titulo_principal = ttk.Label(root, text="Relatórios de Busca de Seriais", font=("Helvetica", 16, "bold"))
titulo_principal.pack(pady=10)

style = ttk.Style(root)
style.theme_use('vista')
style.configure("Result.T-Label", foreground="#006400")

frame_entrada = ttk.LabelFrame(root, text="Escanear Serial")
frame_entrada.pack(padx=10, pady=10, fill="x")

label_serial = ttk.Label(frame_entrada, text="Serial:", font=('Arial', 12, 'bold'))
label_serial.pack(side="left", padx=(10, 5), pady=10)

entry_serial = ttk.Entry(frame_entrada, font=('Arial', 12), width=50)
entry_serial.pack(side="left", fill="x", expand=True, padx=10, pady=10)
entry_serial.focus_set()

contador_label = ttk.Label(frame_entrada, text='Seriais Escaneados: 0', font=('Arial', 10, 'bold'))
contador_label.pack(side='left', padx=10)

entry_serial.bind("<Return>", on_serial_scanned)

frame_botoes = ttk.Frame(root)
frame_botoes.pack(pady=10)

btn_finalizar_lote = ttk.Button(frame_botoes, text="Finalizar Lote", command=finalizar_lote)
btn_finalizar_lote.pack(side='left', padx=5)

btn_sair = ttk.Button(frame_botoes, text="Sair", command=sair_aplicativo)
btn_sair.pack(side='left', padx=5)

frame_resultados = ttk.LabelFrame(root, text="Informações do Equipamento")
frame_resultados.pack(padx=10, pady=10, fill="both", expand=True)

# Adiciona a barra de status na parte inferior da janela
status_label = ttk.Label(root, text="Iniciando...", font=('Arial', 9), relief='sunken', anchor='w')
status_label.pack(side='bottom', fill='x', ipady=2)

root.after(100, iniciar_automacao)
root.mainloop()