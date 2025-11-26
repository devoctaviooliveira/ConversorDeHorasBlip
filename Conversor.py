import pandas as pd
import re
import os
import tkinter as tk
from tkinter import filedialog, messagebox

def converter_tempo(valor):
    """
    Converte valores de tempo nos formatos 'Xd HH:MM:SS' ou 'Xh HH:MM:SS' para 'HH:MM:SS',
    somando dias ou horas conforme necessário. Mantém campos vazios em branco.
    """
    if pd.isna(valor) or str(valor).strip() == '':
        return ''
    valor = str(valor).strip()
    valor = valor.replace('0d', '').strip()

    # Converte 'Xd HH:MM:SS' para 'HH:MM:SS'
    match_d = re.match(r'(\d+)d\s*(\d{1,2}):(\d{2}):(\d{2})', valor)
    if match_d:
        dias = int(match_d.group(1))
        horas = int(match_d.group(2))
        minutos = int(match_d.group(3))
        segundos = int(match_d.group(4))
        total_horas = dias * 24 + horas
        return f"{total_horas}:{minutos:02d}:{segundos:02d}"

    # Converte 'Xh HH:MM:SS' para 'HH:MM:SS'
    match_h = re.match(r'(\d+)h\s*(\d{1,2}):(\d{2}):(\d{2})', valor)
    if match_h:
        horas1 = int(match_h.group(1))
        horas2 = int(match_h.group(2))
        minutos = int(match_h.group(3))
        segundos = int(match_h.group(4))
        total_horas = horas1 + horas2
        return f"{total_horas}:{minutos:02d}:{segundos:02d}"

    # Remove '0h' do início, se existir
    valor = re.sub(r'^0h\s*', '', valor)
    return valor

def processar_arquivo(arquivo_entrada):
    """
    Processa o arquivo CSV ou XLSX selecionado:
    - Detecta o separador do CSV automaticamente.
    - Converte as colunas de tempo usando a função converter_tempo.
    - Salva o arquivo convertido no Desktop do usuário.
    """
    nome, ext = os.path.splitext(arquivo_entrada)

    # Define o caminho do Desktop do usuário
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    base_nome = os.path.basename(nome)  # Nome do arquivo sem caminho
    arquivo_saida = os.path.join(desktop, base_nome + '_convertido.xlsx')

    # Leitura do arquivo de entrada (CSV ou XLSX)
    if ext.lower() == '.csv':
        # Detecta separador (com fallback de encoding)
        with open(arquivo_entrada, 'r', encoding='utf-8', errors='ignore') as f:
            primeira_linha = f.readline()
            sep = ';' if primeira_linha.count(';') > primeira_linha.count(',') else ','
        try:
            df = pd.read_csv(arquivo_entrada, sep=sep, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(arquivo_entrada, sep=sep, encoding='latin-1')
    else:
        df = pd.read_excel(arquivo_entrada)

    # Colunas que serão convertidas
    colunas = ['QueueTime', 'FirstResponseTime', 'AverageAgentResponseTime', 'OperationalTime', 'TicketTotalTime']

    # Aplica a conversão em cada coluna existente
    for col in colunas:
        if col in df.columns:
            df[col] = df[col].apply(converter_tempo)

    # Salva o DataFrame como Excel no Desktop
    df.to_excel(arquivo_saida, index=False)

    return arquivo_saida

def selecionar_arquivo():
    """
    Abre a janela para o usuário selecionar o arquivo.
    Processa o arquivo e exibe mensagem de sucesso ou erro.
    """
    arquivo = filedialog.askopenfilename(
        title="Selecione o arquivo CSV ou XLSX",
        filetypes=[("Arquivos Excel/CSV", "*.csv *.xlsx")]
    )
    if arquivo:
        try:
            saida = processar_arquivo(arquivo)
            messagebox.showinfo("Sucesso", f"Arquivo convertido e salvo no Desktop como:\n{saida}")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro:\n{e}")

# Interface Tkinter estilizada
root = tk.Tk()
root.title("Conversor de Horas Blip")
root.geometry("440x250")
root.configure(bg="#f0f4f8")

# Centraliza a janela na tela
root.update_idletasks()
largura = 440
altura = 250
x = (root.winfo_screenwidth() // 2) - (largura // 2)
y = (root.winfo_screenheight() // 2) - (altura // 2)
root.geometry(f"{largura}x{altura}+{x}+{y}")

# Frame para centralizar conteúdo
frame = tk.Frame(root, bg="#f0f4f8")
frame.pack(expand=True)

label = tk.Label(
    frame,
    text="Selecione o arquivo CSV ou XLSX para converter:",
    font=("Segoe UI", 12, "bold"),
    bg="#f0f4f8",
    fg="#333"
)
label.pack(pady=(30, 18))

botao = tk.Button(
    frame,
    text="Selecionar arquivo",
    command=selecionar_arquivo,
    font=("Segoe UI", 12, "bold"),
    bg="#4f8cff",
    fg="white",
    activebackground="#357ae8",
    activeforeground="white",
    relief="flat",
    padx=20,
    pady=8,
    cursor="hand2"
)
botao.pack(pady=10)

creditos = tk.Label(
    frame,
    text="Desenvolvido por Octavio Oliveira",
    font=("Segoe UI", 9),
    bg="#f0f4f8",
    fg="#888"
)
creditos.pack(side="bottom", pady=(30, 0))

root.mainloop()