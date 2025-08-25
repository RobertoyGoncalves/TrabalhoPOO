import tkinter as tk
from tkinter import messagebox
from models import Remetente

class AppRemetente(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Cadastro de Remetente")
        self.geometry("500x400")

        self.remetente_id = None

        # --- Widgets ---

        # Labels e Entries
        self.lbl_nome = tk.Label(self, text="Nome:")
        self.lbl_nome.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.ent_nome = tk.Entry(self, width=40)
        self.ent_nome.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        self.lbl_email = tk.Label(self, text="Email:")
        self.lbl_email.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.ent_email = tk.Entry(self, width=40)
        self.ent_email.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        # Botões
        self.btn_salvar = tk.Button(self, text="Salvar", command=self.salvar_remetente)
        self.btn_salvar.grid(row=2, column=0, padx=10, pady=10)

        self.btn_limpar = tk.Button(self, text="Limpar", command=self.limpar_campos)
        self.btn_limpar.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        # Listbox
        self.listbox = tk.Listbox(self, width=60, height=10)
        self.listbox.grid(row=3, column=0, columnspan=2, padx=10, pady=5)
        self.listbox.bind("<<ListboxSelect>>", self.ao_selecionar)

        # Botões da Listbox
        self.btn_editar = tk.Button(self, text="Editar", command=self.editar_remetente)
        self.btn_editar.grid(row=4, column=0, padx=10, pady=10)

        self.btn_excluir = tk.Button(self, text="Excluir", command=self.excluir_remetente)
        self.btn_excluir.grid(row=4, column=1, padx=10, pady=10, sticky="w")

        self.btn_atualizar = tk.Button(self, text="Atualizar Lista", command=self.atualizar_lista)
        self.btn_atualizar.grid(row=4, column=1)

        self.atualizar_lista()

    def salvar_remetente(self):
        nome = self.ent_nome.get()
        email = self.ent_email.get()

        if not nome or not email:
            messagebox.showerror("Erro", "Todos os campos devem ser preenchidos.")
            return

        if self.remetente_id: # Atualização
            try:
                remetente = Remetente.get_by_id(self.remetente_id)
                remetente.nome = nome
                remetente.emailAddress = email
                remetente.save()
                messagebox.showinfo("Sucesso", "Remetente atualizado com sucesso!")
                self.remetente_id = None
            except Exception as e:
                messagebox.showerror("Erro", f"Ocorreu um erro ao atualizar: {e}")
        else: # Criação
            try:
                Remetente.create(nome=nome, emailAddress=email)
                messagebox.showinfo("Sucesso", "Remetente salvo com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Ocorreu um erro ao salvar: {e}")
        
        self.limpar_campos()
        self.atualizar_lista()

    def limpar_campos(self):
        self.ent_nome.delete(0, tk.END)
        self.ent_email.delete(0, tk.END)
        self.remetente_id = None

    def atualizar_lista(self):
        self.listbox.delete(0, tk.END)
        for r in Remetente.select():
            self.listbox.insert(tk.END, f"{r.id}: {r.nome} <{r.emailAddress}>")

    def ao_selecionar(self, event):
        selecao = self.listbox.curselection()
        if selecao:
            item_selecionado = self.listbox.get(selecao[0])
            self.remetente_id = int(item_selecionado.split(":")[0])

    def editar_remetente(self):
        if not self.remetente_id:
            messagebox.showwarning("Aviso", "Selecione um remetente para editar.")
            return
        
        try:
            remetente = Remetente.get_by_id(self.remetente_id)
            self.limpar_campos()
            self.ent_nome.insert(0, remetente.nome)
            self.ent_email.insert(0, remetente.emailAddress)
        except Remetente.DoesNotExist:
            messagebox.showerror("Erro", "Remetente não encontrado.")
            self.remetente_id = None

    def excluir_remetente(self):
        if not self.remetente_id:
            messagebox.showwarning("Aviso", "Selecione um remetente para excluir.")
            return

        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir este remetente?"):
            try:
                remetente = Remetente.get_by_id(self.remetente_id)
                remetente.delete_instance()
                messagebox.showinfo("Sucesso", "Remetente excluído com sucesso!")
                self.remetente_id = None
                self.atualizar_lista()
            except Remetente.DoesNotExist:
                messagebox.showerror("Erro", "Remetente não encontrado.")
                self.remetente_id = None

if __name__ == "__main__":
    app = AppRemetente()
    app.mainloop()