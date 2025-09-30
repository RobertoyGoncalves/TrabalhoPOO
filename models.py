from peewee import *
from datetime import datetime

# Cria o banco de dados sqlite com o nome email_system.db
db = SqliteDatabase("email_system.db")

# Classe base para os modelos usarem o mesmo banco
class BaseModel(Model):
    class Meta:
        database = db

# Tabela para armazenar os remetentes
class Remetente(BaseModel):
    nome = CharField()
    # Adicionado unique=True para evitar emails duplicados
    emailAddress = CharField(unique=True)

    # Facilita a exibição do objeto em listboxes e comboboxes
    def __str__(self):
        return f"{self.nome} <{self.emailAddress}>"

# Tabela para armazenar os destinatários
class Destinatario(BaseModel):
    nome = CharField()
    # Adicionado unique=True para evitar emails duplicados
    emailAddress = CharField(unique=True)

    # Facilita a exibição do objeto em listboxes e comboboxes
    def __str__(self):
        return f"{self.nome} <{self.emailAddress}>"

# Tabela para armazenar os emails enviados
class Email(BaseModel):
    titulo = CharField()
    corpo = TextField()
    dataEnvio = DateTimeField(default=datetime.now)
    remetente = ForeignKeyField(Remetente, backref="emails_enviados")

# Tabela para relacionar email com vários destinatários (Muitos-para-Muitos)
class EmailDestinatario(BaseModel):
    email = ForeignKeyField(Email, backref="destinatarios_rel")
    destinatario = ForeignKeyField(Destinatario, backref="emails_recebidos")

# Função para inicializar o banco de dados de forma segura
def inicializar_banco():
    db.connect(reuse_if_open=True)
    db.create_tables([Remetente, Destinatario, Email, EmailDestinatario])
    db.close()

# Executa a inicialização se o script for chamado diretamente
if __name__ == '__main__':
    inicializar_banco()
    print("Banco de dados e tabelas criados com sucesso.")