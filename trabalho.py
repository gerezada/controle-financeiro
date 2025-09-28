import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os

ARQUIVO = "despesas.json"

# Carregar dados
def carregar():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    return []

# Salvar dados
def salvar():
    with open(ARQUIVO, "w") as f:
        json.dump(dados, f, indent=4)

# Adicionar lançamento
def adicionar():
    data = entrada_data.get()
    desc = entrada_desc.get()
    tipo = combo_tipo.get()
    cat = combo_cat.get()
    try:
        valor = float(entrada_valor.get())
    except ValueError:
        messagebox.showerror("Erro", "Digite um valor numérico.")
        return

    if not data or not desc or not tipo or not cat:
        messagebox.showerror("Erro", "Preencha todos os campos.")
        return

    dados.append({"data": data, "desc": desc, "tipo": tipo, "categoria": cat, "valor": valor})
    salvar()
    atualizar_tabela()
    atualizar_total()

    entrada_data.delete(0, tk.END)
    entrada_desc.delete(0, tk.END)
    entrada_valor.delete(0, tk.END)

# Atualizar tabela
def atualizar_tabela():
    for linha in tabela.get_children():
        tabela.delete(linha)
    for item in dados:
        tabela.insert("", tk.END, values=(item["data"], item["desc"], item["tipo"], item["categoria"], item["valor"]))

# Atualizar saldo
def atualizar_total():
    total = 0
    for item in dados:
        if item["tipo"] == "Entrada":
            total += item["valor"]
        else:
            total -= item["valor"]
    lbl_total.config(text=f"Saldo: R$ {total:.2f}")

# Excluir item
def excluir():
    selecionado = tabela.selection()
    if selecionado:
        idx = tabela.index(selecionado)
        dados.pop(idx)
        salvar()
        atualizar_tabela()
        atualizar_total()

# Relatório por categoria (em popup)
def relatorio_categorias():
    categorias = {}
    for item in dados:
        if item["tipo"] == "Saída":
            categorias[item["categoria"]] = categorias.get(item["categoria"], 0) + item["valor"]

    if not categorias:
        messagebox.showinfo("Relatório", "Nenhuma saída registrada.")
        return

    rel = "\n".join([f"{c}: R$ {v:.2f}" for c, v in categorias.items()])
    messagebox.showinfo("Gastos por Categoria", rel)

# Substituto do gráfico de pizza → resumo em texto
def grafico_pizza():
    categorias = {}
    for item in dados:
        if item["tipo"] == "Saída":
            categorias[item["categoria"]] = categorias.get(item["categoria"], 0) + item["valor"]

    if not categorias:
        messagebox.showinfo("Resumo de Gastos", "Nenhuma saída registrada.")
        return

    total = sum(categorias.values())
    rel = "Distribuição de Gastos (% por categoria):\n\n"
    for c, v in categorias.items():
        perc = (v / total) * 100
        rel += f"{c}: R$ {v:.2f} ({perc:.1f}%)\n"

    messagebox.showinfo("Resumo de Gastos", rel)

# Exportar CSV
def exportar():
    caminho = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
    if caminho:
        with open(caminho, "w", newline="") as f:
            f.write("Data,Descrição,Tipo,Categoria,Valor\n")
            for item in dados:
                f.write(f"{item['data']},{item['desc']},{item['tipo']},{item['categoria']},{item['valor']}\n")
        messagebox.showinfo("Sucesso", "Exportado com sucesso!")

# Interface
janela = tk.Tk()
janela.title("Sistema de Controle Financeiro Pessoal")

tk.Label(janela, text="Data:").grid(row=0, column=0)
entrada_data = tk.Entry(janela)
entrada_data.grid(row=0, column=1)

tk.Label(janela, text="Descrição:").grid(row=1, column=0)
entrada_desc = tk.Entry(janela)
entrada_desc.grid(row=1, column=1)

tk.Label(janela, text="Tipo:").grid(row=2, column=0)
combo_tipo = ttk.Combobox(janela, values=["Entrada", "Saída"])
combo_tipo.grid(row=2, column=1)

tk.Label(janela, text="Categoria:").grid(row=3, column=0)
combo_cat = ttk.Combobox(janela, values=["Alimentação", "Transporte", "Lazer", "Saúde", "Educação", "Outros"])
combo_cat.grid(row=3, column=1)

tk.Label(janela, text="Valor:").grid(row=4, column=0)
entrada_valor = tk.Entry(janela)
entrada_valor.grid(row=4, column=1)

tk.Button(janela, text="Adicionar", command=adicionar).grid(row=5, column=0, columnspan=2, pady=5)
tk.Button(janela, text="Excluir Selecionado", command=excluir).grid(row=6, column=0, columnspan=2, pady=5)

tabela = ttk.Treeview(janela, columns=("Data", "Descrição", "Tipo", "Categoria", "Valor"), show="headings")
for col in ("Data", "Descrição", "Tipo", "Categoria", "Valor"):
    tabela.heading(col, text=col)
tabela.grid(row=7, column=0, columnspan=2, pady=10)

lbl_total = tk.Label(janela, text="Saldo: R$ 0.00", font=("Arial", 12, "bold"))
lbl_total.grid(row=8, column=0, columnspan=2)

tk.Button(janela, text="Relatório por Categoria", command=relatorio_categorias).grid(row=9, column=0, columnspan=2, pady=5)
tk.Button(janela, text="Resumo de Gastos (%)", command=grafico_pizza).grid(row=10, column=0, columnspan=2, pady=5)
tk.Button(janela, text="Exportar CSV", command=exportar).grid(row=11, column=0, columnspan=2, pady=5)

# Carrega dados existentes
dados = carregar()
atualizar_tabela()
atualizar_total()

janela.mainloop()
