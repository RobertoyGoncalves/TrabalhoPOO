import tkinter as tk
from tkinter import messagebox, ttk
# Certifique-se de que o arquivo models.py está na mesma pasta
from models import Remetente, Destinatario, Email, EmailDestinatario, db, inicializar_banco

class EmailSystemApp:
    """
    Classe principal que gerencia a aplicação.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gerenciamento de E-mails")
        self.root.geometry("750x600")

        self.FONT_TITULO = ("Arial", 16, "bold")
        self.FONT_BOTAO_GRANDE = ("Arial", 12, "bold")
        
        db.connect(reuse_if_open=True)
        self.root.protocol("WM_DELETE_WINDOW", self.ao_fechar)

        self.criar_menu()
        self.criar_container_frames()
        self.criar_frames()

        self.mostrar_frame("FrameInicio")

    def criar_menu(self):
        menubar = tk.Menu(self.root)
        
        menu_arquivo = tk.Menu(menubar, tearoff=False)
        menu_arquivo.add_command(label="Início", command=lambda: self.mostrar_frame("FrameInicio"))
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Sair", command=self.ao_fechar)
        menubar.add_cascade(label="Arquivo", menu=menu_arquivo)
        
        menu_cadastros = tk.Menu(menubar, tearoff=False)
        menu_cadastros.add_command(label="Remetentes", command=lambda: self.mostrar_frame("FrameGerenciaPessoa", tipo_pessoa="Remetente"))
        menu_cadastros.add_command(label="Destinatários", command=lambda: self.mostrar_frame("FrameGerenciaPessoa", tipo_pessoa="Destinatário"))
        menubar.add_cascade(label="Cadastros", menu=menu_cadastros)
        
        menu_email = tk.Menu(menubar, tearoff=False)
        menu_email.add_command(label="Enviar Novo E-mail", command=lambda: self.mostrar_frame("FrameEnviarEmail"))
        menu_email.add_command(label="Ver E-mails Enviados", command=lambda: self.mostrar_frame("FrameVerEmails"))
        menubar.add_cascade(label="E-mail", menu=menu_email)
        
        menu_sobre = tk.Menu(menubar, tearoff=False)
        menu_sobre.add_command(label="Desenvolvedores", command=lambda: self.mostrar_frame("FrameSobre"))
        menubar.add_cascade(label="Sobre", menu=menu_sobre)

        self.root.config(menu=menubar)

    def criar_container_frames(self):
        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

    def criar_frames(self):
        self.frames = {}
        for F in (FrameInicio, FrameSobre, FrameGerenciaPessoa, FrameEnviarEmail, FrameVerEmails):
            frame_name = F.__name__
            frame = F(self.container, self)
            self.frames[frame_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

    def mostrar_frame(self, nome_frame, tipo_pessoa=None, obj_para_editar=None):
        frame = self.frames[nome_frame]
        
        if nome_frame == "FrameGerenciaPessoa":
            frame.configurar_para(tipo_pessoa)
        elif nome_frame == "FrameEnviarEmail":
             frame.carregar_dados()
             if obj_para_editar:
                 frame.carregar_para_edicao(obj_para_editar)
             elif not frame.email_em_edicao:
                 frame.limpar_campos_envio()
        elif nome_frame == "FrameVerEmails":
             frame.carregar_emails()
        
        frame.tkraise()

    def ao_fechar(self):
        if not db.is_closed():
            db.close()
        self.root.destroy()

class FrameInicio(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        tk.Label(self, text="Sistema de Gerenciamento de E-mails", font=controller.FONT_TITULO).pack(pady=(50, 10))
        tk.Label(self, text="Gerencie seus remetentes, destinatários e envie e-mails de forma simples.", wraplength=400).pack(pady=(0, 40))
        botoes_frame = tk.Frame(self)
        botoes_frame.pack(pady=20)
        tk.Button(botoes_frame, text="Enviar Novo E-mail", width=25, height=2, font=controller.FONT_BOTAO_GRANDE, command=lambda: controller.mostrar_frame("FrameEnviarEmail")).pack(pady=10)
        tk.Button(botoes_frame, text="Ver E-mails Enviados", width=25, height=2, font=controller.FONT_BOTAO_GRANDE, command=lambda: controller.mostrar_frame("FrameVerEmails")).pack(pady=10)

class FrameSobre(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        tk.Label(self, text="Sobre o Sistema", font=controller.FONT_TITULO).pack(pady=(50, 20))
        info_text = "Este sistema foi desenvolvido por:\nRoberto\nDaniely\n\nVersão: 1.3 | Ano: 2025"
        tk.Label(self, text=info_text, justify="center").pack(pady=10)

class FrameGerenciaPessoa(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.modelo = None
        self.id_selecionado = None
        self.lbl_titulo = tk.Label(self, text="", font=controller.FONT_TITULO)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, padx=10, pady=10)
        tk.Label(self, text="Nome:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.ent_nome = tk.Entry(self, width=40)
        self.ent_nome.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        tk.Label(self, text="Email:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.ent_email = tk.Entry(self, width=40)
        self.ent_email.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text="Salvar", command=self.salvar).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Limpar", command=self.limpar_campos).pack(side="left", padx=5)
        self.listbox = tk.Listbox(self, width=70, height=15)
        self.listbox.grid(row=4, column=0, columnspan=2, padx=10, pady=5)
        self.listbox.bind("<<ListboxSelect>>", self.ao_selecionar)
        list_btn_frame = tk.Frame(self)
        list_btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        tk.Button(list_btn_frame, text="Carregar para Edição", command=self.editar).pack(side="left", padx=5)
        tk.Button(list_btn_frame, text="Excluir Selecionado", command=self.excluir).pack(side="left", padx=5)

    def configurar_para(self, tipo):
        self.modelo = Remetente if tipo == "Remetente" else Destinatario
        self.lbl_titulo.config(text=f"Cadastro de {tipo}s")
        self.limpar_campos()
        self.atualizar_lista()

    
    def atualizar_lista(self):
        self.listbox.delete(0, tk.END)
        for item in self.modelo.select():
            self.listbox.insert(tk.END, f"{item.id}: {item}")

    def ao_selecionar(self, event=None):
        selecao = self.listbox.curselection()
        if selecao:
            self.id_selecionado = int(self.listbox.get(selecao[0]).split(":")[0])
        else:
            self.id_selecionado = None

    def limpar_campos(self):
        self.ent_nome.delete(0, tk.END)
        self.ent_email.delete(0, tk.END)
        self.listbox.selection_clear(0, tk.END)
        self.id_selecionado = None

    def salvar(self):
        nome = self.ent_nome.get().strip()
        email = self.ent_email.get().strip()
        if not nome or not email:
            messagebox.showerror("Erro", "Nome e E-mail são obrigatórios.")
            return
        try:
            if self.id_selecionado:
                item = self.modelo.get_by_id(self.id_selecionado)
                item.nome, item.emailAddress = nome, email
                item.save()
            else:
                self.modelo.create(nome=nome, emailAddress=email)
            messagebox.showinfo("Sucesso", f"{self.modelo.__name__} salvo com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")
        self.limpar_campos()
        self.atualizar_lista()

    def editar(self):
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione um item para editar.")
            return
        try:
            item = self.modelo.get_by_id(self.id_selecionado)
            self.limpar_campos()
            self.ent_nome.insert(0, item.nome)
            self.ent_email.insert(0, item.emailAddress)
            self.id_selecionado = item.id
        except self.modelo.DoesNotExist:
            messagebox.showerror("Erro", "Item não encontrado.")
            self.limpar_campos()
            self.atualizar_lista()

    def excluir(self):
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione um item para excluir.")
            return
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir este item?"):
            try:
                self.modelo.get_by_id(self.id_selecionado).delete_instance(recursive=True)
                messagebox.showinfo("Sucesso", "Item excluído com sucesso!")
            except self.modelo.DoesNotExist:
                messagebox.showerror("Erro", "Item não encontrado.")
            self.limpar_campos()
            self.atualizar_lista()

class FrameEnviarEmail(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.email_em_edicao = None
        tk.Label(self, text="Compor E-mail", font=controller.FONT_TITULO).grid(row=0, column=0, columnspan=2, padx=10, pady=10)
        tk.Label(self, text="De (Remetente):").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.combo_remetente = ttk.Combobox(self, width=50, state="readonly")
        self.combo_remetente.grid(row=1, column=1, padx=10, pady=5, sticky="w")
        tk.Label(self, text="Para (Destinatários):").grid(row=2, column=0, padx=10, pady=5, sticky="nw")
        self.listbox_destinatarios = tk.Listbox(self, width=52, height=8, selectmode="multiple", exportselection=False)
        self.listbox_destinatarios.grid(row=2, column=1, padx=10, pady=5, sticky="w")
        tk.Label(self, text="Título:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.ent_titulo = tk.Entry(self, width=52)
        self.ent_titulo.grid(row=3, column=1, padx=10, pady=5, sticky="w")
        tk.Label(self, text="Corpo:").grid(row=4, column=0, padx=10, pady=5, sticky="nw")
        self.txt_corpo = tk.Text(self, width=52, height=10)
        self.txt_corpo.grid(row=4, column=1, padx=10, pady=5, sticky="w")
        self.btn_salvar = tk.Button(self, text="Enviar E-mail", command=self.salvar_ou_atualizar_email)
        self.btn_salvar.grid(row=5, column=1, padx=10, pady=20, sticky="e")

    def carregar_dados(self):
        remetentes = list(Remetente.select())
        self.combo_remetente['values'] = [str(r) for r in remetentes]
        self.remetentes_map = {str(r): r for r in remetentes}
        self.listbox_destinatarios.delete(0, tk.END)
        destinatarios = list(Destinatario.select())
        self.destinatarios_map = {i: d for i, d in enumerate(destinatarios)}
        for d in destinatarios:
            self.listbox_destinatarios.insert(tk.END, str(d))
    
    def carregar_para_edicao(self, email_obj):
        self.limpar_campos_envio()
        self.email_em_edicao = email_obj
        self.btn_salvar.config(text="Salvar Alterações")
        self.combo_remetente.set(str(email_obj.remetente))
        self.ent_titulo.insert(0, email_obj.titulo)
        self.txt_corpo.insert("1.0", email_obj.corpo)
        destinatarios_atuais_ids = {rel.destinatario.id for rel in email_obj.destinatarios_rel}
        for i, dest_obj in self.destinatarios_map.items():
            if dest_obj.id in destinatarios_atuais_ids:
                self.listbox_destinatarios.selection_set(i)

    def salvar_ou_atualizar_email(self):
        remetente_str = self.combo_remetente.get()
        indices_dest = self.listbox_destinatarios.curselection()
        titulo = self.ent_titulo.get().strip()
        corpo = self.txt_corpo.get("1.0", tk.END).strip()
        if not all([remetente_str, indices_dest, titulo, corpo]):
            messagebox.showerror("Erro", "Todos os campos são obrigatórios.")
            return
        try:
            remetente_obj = self.remetentes_map[remetente_str]
            novos_destinatarios = [self.destinatarios_map[i] for i in indices_dest]
            if self.email_em_edicao:
                email = self.email_em_edicao
                email.remetente, email.titulo, email.corpo = remetente_obj, titulo, corpo
                email.save()
                EmailDestinatario.delete().where(EmailDestinatario.email == email).execute()
                for dest in novos_destinatarios:
                    EmailDestinatario.create(email=email, destinatario=dest)
                messagebox.showinfo("Sucesso", "E-mail atualizado com sucesso!")
            else:
                novo_email = Email.create(titulo=titulo, corpo=corpo, remetente=remetente_obj)
                for dest in novos_destinatarios:
                    EmailDestinatario.create(email=novo_email, destinatario=dest)
                messagebox.showinfo("Sucesso", "E-mail enviado e salvo no banco de dados!")
            self.limpar_campos_envio()
            self.controller.mostrar_frame("FrameVerEmails")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível salvar o e-mail: {e}")
    
    def limpar_campos_envio(self):
        self.email_em_edicao = None
        self.btn_salvar.config(text="Enviar E-mail")
        self.combo_remetente.set('')
        self.listbox_destinatarios.selection_clear(0, tk.END)
        self.ent_titulo.delete(0, tk.END)
        self.txt_corpo.delete("1.0", tk.END)

class FrameVerEmails(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.emails_map = {}
        tk.Label(self, text="E-mails Enviados", font=controller.FONT_TITULO).pack(pady=10)
        self.listbox_emails = tk.Listbox(self, width=90, height=20, exportselection=False)
        self.listbox_emails.pack(pady=10, padx=20)
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Ver E-mail Completo", command=self.ver_email_selecionado).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Editar E-mail", command=self.editar_email_selecionado).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Excluir E-mail", command=self.excluir_email_selecionado).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Atualizar Lista", command=self.carregar_emails).pack(side="left", padx=5)

    def _get_selected_email(self):
        selecao = self.listbox_emails.curselection()
        if not selecao:
            messagebox.showwarning("Atenção", "Selecione um e-mail na lista.")
            return None
        return self.emails_map[selecao[0]]

    def carregar_emails(self):
        self.listbox_emails.delete(0, tk.END)
        self.emails_map.clear()
        for i, email in enumerate(Email.select().order_by(Email.dataEnvio.desc())):
            texto_item = f"ID: {email.id} | Título: {email.titulo} | Remetente: {email.remetente.nome}"
            self.listbox_emails.insert(tk.END, texto_item)
            self.emails_map[i] = email

    def ver_email_selecionado(self):
        email_obj = self._get_selected_email()
        if not email_obj: return
        lista_destinatarios = [rel.destinatario for rel in email_obj.destinatarios_rel]
        self.mostrar_janela_email(email_obj, lista_destinatarios)

    def editar_email_selecionado(self):
        email_obj = self._get_selected_email()
        if not email_obj: return
        self.controller.mostrar_frame("FrameEnviarEmail", obj_para_editar=email_obj)

    def excluir_email_selecionado(self):
        email_obj = self._get_selected_email()
        if not email_obj: return
        if messagebox.askyesno("Confirmar Exclusão", f"Tem certeza que deseja excluir o e-mail '{email_obj.titulo}'?"):
            try:
                with db.atomic():
                    EmailDestinatario.delete().where(EmailDestinatario.email == email_obj).execute()
                    email_obj.delete_instance()
                messagebox.showinfo("Sucesso", "E-mail excluído com sucesso!")
                self.carregar_emails()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível excluir o e-mail: {e}")
    
    def mostrar_janela_email(self, email, destinatarios):
        janela = tk.Toplevel(self)
        janela.title(f"Visualizando E-mail ID: {email.id}")
        janela.geometry("600x500")
        remetente_str = f"De: {email.remetente}"
        dest_str = "Para: " + ", ".join([str(d) for d in destinatarios])
        data_str = f"Enviado em: {email.dataEnvio.strftime('%d/%m/%Y às %H:%M:%S')}"
        titulo_str = f"Título: {email.titulo}"
        tk.Label(janela, text=remetente_str, justify="left").pack(anchor="w", padx=10, pady=2)
        tk.Label(janela, text=dest_str, justify="left").pack(anchor="w", padx=10, pady=2)
        tk.Label(janela, text=data_str, justify="left").pack(anchor="w", padx=10, pady=2)
        tk.Label(janela, text=titulo_str, font=("Arial", 12, "bold"), justify="left").pack(anchor="w", padx=10, pady=5)
        ttk.Separator(janela, orient='horizontal').pack(fill='x', padx=10, pady=5)
        corpo_frame = tk.Frame(janela)
        corpo_frame.pack(fill="both", expand=True, padx=10, pady=5)
        txt_corpo = tk.Text(corpo_frame, wrap="word", height=20, width=70)
        txt_corpo.insert("1.0", email.corpo)
        txt_corpo.config(state="disabled")
        scrollbar = tk.Scrollbar(corpo_frame, command=txt_corpo.yview)
        txt_corpo['yscrollcommand'] = scrollbar.set
        scrollbar.pack(side="right", fill="y")
        txt_corpo.pack(side="left", fill="both", expand=True)
        tk.Button(janela, text="Fechar", command=janela.destroy).pack(pady=10)

if __name__ == "__main__":
    inicializar_banco()
    app_root = tk.Tk()
    app = EmailSystemApp(app_root)
    app_root.mainloop()