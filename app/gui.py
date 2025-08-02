import tkinter.ttk as ttk
import tkinter as tk
from tkinter import messagebox
from app.database import SessionLocal
from app.models import Entrada, Saida
from datetime import datetime


class GestorFinanceiroGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor Financeiro")
        self.root.geometry("300x300")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TEntry", font=("Segoe UI", 10))
        style.configure("TCombobox", font=("Segoe UI", 10))

        ttk.Button(root, text="Adicionar Entrada", width=20, command=self.adicionar_entrada).pack(pady=5)
        ttk.Button(root, text="Adicionar Saída", width=20, command=self.adicionar_saida).pack(pady=5)
        ttk.Button(root, text="Ver Saldo", width=20, command=self.ver_saldo).pack(pady=5)
        ttk.Button(root, text="Listar Movimentações", width=20, command=self.listar_movimentacoes).pack(pady=5)
        ttk.Button(root, text="Sair", width=20, command=root.quit).pack(pady=5)

    def adicionar_entrada(self):
        self.abrir_janela_form(tipo="entrada")

    def adicionar_saida(self):
        self.abrir_janela_form(tipo="saida")

    def abrir_janela_form(self, tipo):
        form = tk.Toplevel(self.root)
        form.title(f"Nova {tipo.capitalize()}")

        ttk.Label(form, text="Descrição:").pack()
        desc_entry = ttk.Entry(form, width=30)
        desc_entry.pack()

        ttk.Label(form, text="Valor (R$):").pack()
        valor_entry = ttk.Entry(form, width=30)
        valor_entry.pack()

        def salvar():
            descricao = desc_entry.get().strip()
            if not descricao:
                messagebox.showerror("Erro", "A descrição não pode ficar vazia.")
                return
            valor_str = valor_entry.get().strip()
            if not valor_str:
                messagebox.showerror("Erro", "O valor não pode ficar vazio.")
                return
            try:
                valor = float(valor_str)
                if valor <= 0:
                    messagebox.showerror("Erro", "O valor deve ser maior que zero.")
                    return
            except ValueError:
                messagebox.showerror("Erro", "Valor inválido! Digite um número válido.")
                return

            with SessionLocal() as session:
                if tipo == "entrada":
                    registro = Entrada(descricao=descricao, valor=valor)
                else:
                    registro = Saida(descricao=descricao, valor=valor)

                session.add(registro)
                session.commit()

            messagebox.showinfo("Sucesso", f"{tipo.capitalize()} registrada!")
            form.destroy()

        ttk.Button(form, text="Salvar", command=salvar).pack(pady=5)

    def ver_saldo(self):
        with SessionLocal() as session:
            total_entradas = sum(e.valor for e in session.query(Entrada).all())
            total_saidas = sum(s.valor for s in session.query(Saida).all())
            saldo = total_entradas - total_saidas

        messagebox.showinfo("Saldo Total", f"Saldo: R$ {saldo:.2f}")

    def listar_movimentacoes(self):
        janela = tk.Toplevel(self.root)
        janela.title("Movimentações")
        janela.geometry("750x500")

        filtro_frame = ttk.Frame(janela)
        filtro_frame.pack(pady=10)

        self.tipo_var = tk.StringVar()
        self.desc_var = tk.StringVar()

        ttk.Label(filtro_frame, text="Tipo:").grid(row=0, column=0)
        self.tipo_combo = ttk.Combobox(filtro_frame, textvariable=self.tipo_var, values=["Todos", "Entrada", "Saída"], state="readonly", width=10)
        self.tipo_combo.set("Todos")
        self.tipo_combo.grid(row=0, column=1, padx=5)

        ttk.Label(filtro_frame, text="Descrição contém:").grid(row=0, column=2)
        self.desc_entry = ttk.Entry(filtro_frame, textvariable=self.desc_var, width=20)
        self.desc_entry.grid(row=0, column=3, padx=5)

        ttk.Button(filtro_frame, text="Aplicar Filtros", command=self.carregar_dados).grid(row=0, column=4, padx=5)
        ttk.Button(filtro_frame, text="Limpar Filtros", command=self.limpar_filtros).grid(row=0, column=5, padx=5)

        self.tree_frame = ttk.Frame(janela)
        self.tree_frame.pack(fill=tk.BOTH, expand=True)

        colunas = ("tipo", "data", "descricao", "valor")
        self.tree = ttk.Treeview(self.tree_frame, columns=colunas, show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.heading("tipo", text="Tipo")
        self.tree.heading("data", text="Data")
        self.tree.heading("descricao", text="Descrição")
        self.tree.heading("valor", text="Valor (R$)")

        self.tree.column("tipo", width=80, anchor=tk.CENTER)
        self.tree.column("data", width=100, anchor=tk.CENTER)
        self.tree.column("descricao", width=300)
        self.tree.column("valor", width=100, anchor=tk.E)

        self.carregar_dados()

        btn_frame = ttk.Frame(janela)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Excluir selecionado", command=lambda: self.excluir_item(self.tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Editar selecionado", command=lambda: self.editar_item(self.tree)).pack(side=tk.LEFT, padx=5)

    def carregar_dados(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        with SessionLocal() as session:
            entradas = session.query(Entrada).all()
            saidas = session.query(Saida).all()

        desc_filtro = self.desc_var.get().strip().lower()
        tipo_filtro = self.tipo_var.get()

        if tipo_filtro in ["Todos", "Entrada"]:
            for e in entradas:
                if desc_filtro in e.descricao.lower():
                    self.tree.insert("", tk.END, iid=f"entrada_{e.id}", values=("Entrada", e.data.strftime("%d/%m/%Y"), e.descricao, f"{e.valor:.2f}"))

        if tipo_filtro in ["Todos", "Saída"]:
            for s in saidas:
                if desc_filtro in s.descricao.lower():
                    self.tree.insert("", tk.END, iid=f"saida_{s.id}", values=("Saída", s.data.strftime("%d/%m/%Y"), s.descricao, f"{s.valor:.2f}"))

    def limpar_filtros(self):
        self.tipo_combo.set("Todos")
        self.desc_var.set("")
        self.carregar_dados()

    def excluir_item(self, tree):
        selecionado = tree.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um item para excluir.")
            return

        item_id = selecionado[0]
        tipo, id_str = item_id.split('_')
        registro_id = int(id_str)

        confirm = messagebox.askyesno("Confirmação", f"Excluir {tipo.capitalize()} selecionada?")
        if not confirm:
            return

        with SessionLocal() as session:
            if tipo == "entrada":
                registro = session.query(Entrada).filter_by(id=registro_id).first()
            else:
                registro = session.query(Saida).filter_by(id=registro_id).first()

            if registro:
                session.delete(registro)
                session.commit()
                messagebox.showinfo("Sucesso", f"{tipo.capitalize()} excluída com sucesso!")
                tree.delete(item_id)
            else:
                messagebox.showerror("Erro", "Registro não encontrado no banco de dados.")

    def editar_item(self, tree):
        selecionado = tree.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um item para editar.")
            return

        item_id = selecionado[0]
        tipo, id_str = item_id.split('_')
        registro_id = int(id_str)

        with SessionLocal() as session:
            if tipo == "entrada":
                registro = session.query(Entrada).filter_by(id=registro_id).first()
            else:
                registro = session.query(Saida).filter_by(id=registro_id).first()

        if not registro:
            messagebox.showerror("Erro", "Registro não encontrado no banco de dados.")
            return

        form = tk.Toplevel(self.root)
        form.title(f"Editar {tipo.capitalize()}")

        ttk.Label(form, text="Descrição:").pack()
        desc_entry = ttk.Entry(form, width=30)
        desc_entry.pack()
        desc_entry.insert(0, registro.descricao)

        ttk.Label(form, text="Valor (R$):").pack()
        valor_entry = ttk.Entry(form, width=30)
        valor_entry.pack()
        valor_entry.insert(0, f"{registro.valor:.2f}")

        def salvar():
            nova_descricao = desc_entry.get().strip()
            if not nova_descricao:
                messagebox.showerror("Erro", "A descrição não pode ficar vazia.")
                return
            valor_str = valor_entry.get().strip()
            if not valor_str:
                messagebox.showerror("Erro", "O valor não pode ficar vazio.")
                return
            try:
                novo_valor = float(valor_str)
                if novo_valor <= 0:
                    messagebox.showerror("Erro", "O valor deve ser maior que zero.")
                    return
            except ValueError:
                messagebox.showerror("Erro", "Valor inválido! Digite um número válido.")
                return

            with SessionLocal() as session:
                if tipo == "entrada":
                    reg = session.query(Entrada).filter_by(id=registro_id).first()
                else:
                    reg = session.query(Saida).filter_by(id=registro_id).first()

                if reg:
                    reg.descricao = nova_descricao
                    reg.valor = novo_valor
                    session.commit()
                    messagebox.showinfo("Sucesso", f"{tipo.capitalize()} atualizada com sucesso!")
                    tree.item(item_id, values=(tipo.capitalize(), reg.data.strftime("%d/%m/%Y"), nova_descricao, f"{novo_valor:.2f}"))
                    form.destroy()
                else:
                    messagebox.showerror("Erro", "Registro não encontrado no banco de dados.")


if __name__ == "__main__":
    root = tk.Tk()
    app = GestorFinanceiroGUI(root)
    root.mainloop()
