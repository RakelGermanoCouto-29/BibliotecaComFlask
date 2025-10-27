from datetime import datetime
import sqlite3
from classes import *

def listar_usuarios(conexao):
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM usuarios")
    return cursor.fetchall()

def valida_data(data_publicacao):
    try:
        data_validada = datetime.strptime(data_publicacao, "%d-%m-%Y")
        data_formatada = data_validada.strftime("%Y-%m-%d")
        return data_formatada
    except ValueError:
        print("❌ Data inválida. Tente novamente no formato DD-MM-AAAA.")
        return None

# Funções de banco
def cadastrar_livros(conexao, livro):
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO livros (isbn, titulo, subtitulo, editora, ano_publicacao, idioma) VALUES (?, ?, ?, ?, ?, ?)", livro.para_tupla())
    conexao.commit()
    print("✅ Livro cadastrado!")
    return True


def listar_livros(conexao):
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM livros")
    return cursor.fetchall()

def cadastrar_usuarios(conexao, usuario):
    cursor = conexao.cursor()
    cursor.execute("INSERT INTO usuarios (cpf, nome, data_nascimento, email, telefone) VALUES (?, ?, ?, ?, ?)", usuario.para_tupla())
    conexao.commit()
    print("✅ Usuário cadastrado!")
    return True

def buscar_e_alterar_livro(conexao):
    conexao.row_factory = sqlite3.Row  # permite acessar colunas por nome
    cursor = conexao.cursor()
    isbn = input("Digite o ISBN do livro que deseja alterar: ")

    # Busca o livro pelo ISBN
    cursor.execute("SELECT * FROM livros WHERE isbn = ?", (isbn,))
    livro_encontrado = cursor.fetchone()

    if not livro_encontrado:
        print("❌ Livro não encontrado!")
        return False

    print("\n📘 Livro encontrado:")
    print(f"Título: {livro_encontrado['titulo']}")
    print(f"Subtítulo: {livro_encontrado['subtitulo']}")
    print(f"Editora: {livro_encontrado['editora']}")
    print(f"Ano de Publicação: {livro_encontrado['ano_publicacao']}")
    print(f"Idioma: {livro_encontrado['idioma']}")
    print(f"ISBN: {livro_encontrado['isbn']}\n")

    confirmar = input("Deseja alterar este livro? (s/n): ").lower()
    if confirmar != 's':
        print("Operação cancelada.")
        return False

    alterar_livros(conexao, isbn)
    return True


def alterar_livros(conexao, isbn):
    titulo = input("Novo título: ")
    subtitulo = input("Novo subtítulo: ")
    editora = input("Nova editora: ")

    # Validação da data
    while True:
        data_publicacao = input("Nova data de publicação (DD-MM-AAAA): ")
        data_publicacao_valida = valida_data(data_publicacao)
        if data_publicacao_valida:
            break

    idioma = input("Novo idioma: ")

    livro = Livro(titulo, subtitulo, editora, data_publicacao_valida, idioma, isbn)
    cursor = conexao.cursor()
    cursor.execute("""
        UPDATE livros
        SET titulo = ?, subtitulo = ?, editora = ?, ano_publicacao = ?, idioma = ?
        WHERE isbn = ?
    """, livro.para_tupla())
    conexao.commit()
    print("✅ Livro alterado com sucesso!")
    return True


def buscar_e_alterar_usuario(conexao):
    conexao.row_factory = sqlite3.Row  # permite acessar colunas por nome
    cursor = conexao.cursor()
    cpf = input("Digite o CPF do usuário que deseja alterar: ")

    # Busca o usuário pelo CPF
    cursor.execute("SELECT * FROM usuarios WHERE cpf = ?", (cpf,))
    usuario_encontrado = cursor.fetchone()

    if not usuario_encontrado:
        print("❌ Usuário não encontrado!")
        return False

    print("\n📘 Usuário encontrado:")
    print(f"Nome: {usuario_encontrado['nome']}")
    print(f"CPF: {usuario_encontrado['cpf']}")
    print(f"Data de Nascimento: {usuario_encontrado['data_nascimento']}")
    print(f"Email: {usuario_encontrado['email']}")
    print(f"Telefone: {usuario_encontrado['telefone']}\n")

    confirmar = input("Deseja alterar este usuário? (s/n): ").lower()
    if confirmar != 's':
        print("Operação cancelada.")
        return False

    alterar_usuario(conexao, cpf)
    return True


def alterar_usuario(conexao, cpf):
    nome = input("Novo nome: ")
    data_nascimento = input("Nova data de nascimento (DD-MM-AAAA): ")
    email = input("Novo email: ")
    telefone = input("Novo telefone: ")

    usuario = Usuario(cpf, nome, data_nascimento, email, telefone)
    cursor = conexao.cursor()
    cursor.execute("""
        UPDATE usuarios
        SET nome = ?, data_nascimento = ?, email = ?, telefone = ?
        WHERE cpf = ?
    """, (usuario.nome, usuario.data_nascimento, usuario.email, usuario.telefone, usuario.cpf))
    conexao.commit()
    print("✅ Usuário alterado com sucesso!")
    return True

def buscar_e_deletar_livro(conexao):
    conexao.row_factory = sqlite3.Row  # permite acessar colunas por nome
    cursor = conexao.cursor()
    isbn = input("Digite o ISBN do livro que deseja deletar: ")

    # Busca o livro pelo ISBN
    cursor.execute("SELECT * FROM livros WHERE isbn = ?", (isbn,))
    livro_encontrado = cursor.fetchone()

    if not livro_encontrado:
        print("❌ Livro não encontrado!")
        return False

    print("\n📘 Livro encontrado:")
    print(f"Título: {livro_encontrado['titulo']}")
    print(f"Subtítulo: {livro_encontrado['subtitulo']}")
    print(f"Editora: {livro_encontrado['editora']}")
    print(f"Ano de Publicação: {livro_encontrado['ano_publicacao']}")
    print(f"Idioma: {livro_encontrado['idioma']}")
    print(f"ISBN: {livro_encontrado['isbn']}")

    confirmar = input("Deseja realmente deletar este usuário? (s/n): ").lower()
    if confirmar != 's':
        print("Operação cancelada.")
        return False

    deletar_livro(conexao, isbn)
    return True


def deletar_livro(conexao, isbn):
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM livros WHERE isbn = ?", (isbn,))
    conexao.commit()
    print("✅ Livro deletado com sucesso!")
    return True


def buscar_e_deletar_usuario(conexao):
    conexao.row_factory = sqlite3.Row  # permite acessar colunas por nome
    cursor = conexao.cursor()
    cpf = input("Digite o CPF do usuário que deseja deletar: ")

    # Busca o usuário pelo CPF
    cursor.execute("SELECT * FROM usuarios WHERE cpf = ?", (cpf,))
    usuario_encontrado = cursor.fetchone()

    if not usuario_encontrado:
        print("❌ Usuário não encontrado!")
        return False

    print("\n📘 Usuário encontrado:")
    print(f"Nome: {usuario_encontrado['nome']}")
    print(f"CPF: {usuario_encontrado['cpf']}")
    print(f"Data de Nascimento: {usuario_encontrado['data_nascimento']}")
    print(f"Email: {usuario_encontrado['email']}")
    print(f"Telefone: {usuario_encontrado['telefone']}\n")

    confirmar = input("Deseja alterar este usuário? (s/n): ").lower()
    if confirmar != 's':
        print("Operação cancelada.")
        return False

    deletar_usuario(conexao, cpf)
    return True


def deletar_usuario(conexao, cpf):
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM usuarios WHERE cpf = ?", (cpf,))
    conexao.commit()
    print("✅ Usuário deletado com sucesso!")

    return True


def cadastro_emprestimo(conexao):
    cursor = conexao.cursor()

    print("\n📘 Cadastro de Empréstimo")

    # Solicita o CPF e verifica se o usuário existe
    cpf = input("CPF do usuário: ")
    cursor.execute("SELECT nome FROM usuarios WHERE cpf = ?", (cpf,))
    usuario = cursor.fetchone()
    if not usuario:
        print("❌ Usuário não encontrado!")
        return False

    # Solicita o ISBN e verifica se o livro existe
    isbn = input("ISBN do livro: ")
    cursor.execute("SELECT titulo FROM livros WHERE isbn = ?", (isbn,))
    livro = cursor.fetchone()
    if not livro:
        print("❌ Livro não encontrado!")
        return False

    # Verifica se o livro já está emprestado (sem data de devolução)
    cursor.execute("""
        SELECT * FROM emprestimos
        WHERE isbn = ? AND data_devolucao IS NULL
    """, (isbn,))
    emprestimo_ativo = cursor.fetchone()
    if emprestimo_ativo:
        print("⚠️ Este livro já está emprestado e ainda não foi devolvido.")
        return False

    # Confirma o empréstimo
    print(f"\nUsuário: {usuario[0]}")
    print(f"Livro: {livro[0]}")
    confirmar = input("Deseja registrar o empréstimo? (s/n): ").lower()
    if confirmar != 's':
        print("Operação cancelada.")
        return False

    # Registra o empréstimo
    cursor.execute("""
        INSERT INTO emprestimos (isbn, cpf)
        VALUES (?, ?)
    """, (isbn, cpf))
    conexao.commit()

    print("✅ Empréstimo registrado com sucesso!")
    return True

def finalizar_emprestimo(conexao, emprestimo_id):
    cursor = conexao.cursor()
    data_atual = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
        UPDATE emprestimos
        SET data_devolucao = ?
        WHERE id_emprestimo = ? AND data_devolucao IS NULL
    """, (data_atual, emprestimo_id))
    conexao.commit()

    print("✅ Empréstimo finalizado com sucesso!")
    return True


def listar_emprestimos(conexao):
    """
    Retorna todos os empréstimos, com nome do usuário, título do livro,
    data de empréstimo e status de devolução.
    """
    conexao.row_factory = sqlite3.Row  # para acessar por nomes de coluna
    cursor = conexao.cursor()
    cursor.execute("""
        SELECT e.id_emprestimo,
            e.isbn,
            e.cpf,
            e.data_emprestimo,
            e.data_devolucao,
            u.nome AS usuario_nome,
            l.titulo AS livro_titulo
        FROM emprestimos e
        JOIN usuarios u ON e.cpf = u.cpf
        JOIN livros l ON e.isbn = l.isbn
        ORDER BY e.data_emprestimo DESC
    """)

    emprestimos = []
    for row in cursor.fetchall():
        emprestimos.append({
            "id": row["id_emprestimo"],  # aqui também deve mudar
            "isbn": row["isbn"],
            "cpf": row["cpf"],
            "data_emprestimo": row["data_emprestimo"],
            "data_devolucao": row["data_devolucao"],
            "usuario_nome": row["usuario_nome"],
            "livro_titulo": row["livro_titulo"],
            "finalizado": True if row["data_devolucao"] else False
        })

    return emprestimos
