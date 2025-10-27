from flask import Flask, render_template, request, redirect, url_for, flash
from banco import conection
from classes import Livro, Usuario
from function import *

app = Flask(__name__)
app.secret_key = "biblioteca2025"

# ============ ROTAS ============

@app.route("/")
def index():
    return render_template("index.html")

# ---- LIVROS ----
@app.route("/livros")
def listar_livros_web():
    conexao = conection()
    livros = listar_livros(conexao)
    return render_template("livros.html", livros=livros)

@app.route("/livros/novo", methods=["GET", "POST"])
def cadastrar_livro_web():
    if request.method == "POST":
        titulo = request.form["titulo"]
        subtitulo = request.form["subtitulo"]
        editora = request.form["editora"]
        data_publicacao = valida_data(request.form["data_publicacao"])
        idioma = request.form["idioma"]
        isbn = request.form["isbn"]

        livro = Livro(titulo, subtitulo, editora, data_publicacao, idioma, isbn)
        cadastrar_livros(conection(), livro)
        flash("Livro cadastrado com sucesso!", "success")
        return redirect(url_for("listar_livros_web"))

    return render_template("form_livro.html", action="Cadastrar", livro=None)

@app.route("/livros/editar/<isbn>", methods=["GET", "POST"])
def editar_livro_web(isbn):
    conexao = conection()
    cursor = conexao.cursor()

    if request.method == "POST":
        titulo = request.form["titulo"]
        subtitulo = request.form["subtitulo"]
        editora = request.form["editora"]
        data_publicacao = valida_data(request.form["data_publicacao"])
        idioma = request.form["idioma"]

        cursor.execute("""
            UPDATE livros
            SET titulo=?, subtitulo=?, editora=?, ano_publicacao=?, idioma=?
            WHERE isbn=?
        """, (titulo, subtitulo, editora, data_publicacao, idioma, isbn))
        conexao.commit()

        flash("Livro alterado com sucesso!", "info")
        return redirect(url_for("listar_livros_web"))

    cursor.execute("SELECT * FROM livros WHERE isbn=?", (isbn,))
    row = cursor.fetchone()
    if row:
        livro = Livro(row[1], row[2], row[3], row[4], row[5], row[0])
    else:
        livro = None

    return render_template("form_livro.html", action="Editar", livro=livro)


@app.route("/livros/deletar/<isbn>")
def deletar_livro_web(isbn):
    conexao = conection()
    deletar_livro(conexao, isbn)
    flash("Livro deletado!", "warning")
    return redirect(url_for("listar_livros_web"))


# ---- USUÁRIOS ----
@app.route("/usuarios")
def listar_usuarios_web():
    conexao = conection()
    usuarios = listar_usuarios(conexao)
    return render_template("usuarios.html", usuarios=usuarios)


@app.route("/usuarios/novo", methods=["GET", "POST"])
def cadastrar_usuario_web():
    if request.method == "POST":
        cpf = request.form["cpf"]
        nome = request.form["nome"]
        data_nascimento = valida_data(request.form["data_nascimento"])
        email = request.form["email"]
        telefone = request.form["telefone"]

        usuario = Usuario(cpf, nome, data_nascimento, email, telefone)

        cadastrar_usuarios(conection(), usuario)
        flash("Usuário cadastrado com sucesso!", "success")
        return redirect(url_for("listar_usuarios_web"))

    return render_template("form_usuario.html", action="Cadastrar", usuario=None)


@app.route("/usuarios/editar/<cpf>", methods=["GET", "POST"])
def editar_usuario_web(cpf):
    conexao = conection()
    conexao.row_factory = sqlite3.Row  # permite acessar colunas por nome
    cursor = conexao.cursor()

    if request.method == "POST":
        nome = request.form["nome"]
        data_nascimento = valida_data(request.form["data_nascimento"])
        email = request.form["email"]
        telefone = request.form["telefone"]

        cursor.execute("""
            UPDATE usuarios
            SET nome=?, data_nascimento=?, email=?, telefone=?
            WHERE cpf=?
        """, (nome, data_nascimento, email, telefone, cpf))
        conexao.commit()

        flash("Usuário alterado com sucesso!", "info")
        return redirect(url_for("listar_usuarios_web"))

    # --- GET: busca usuário para preencher o formulário ---
    cursor.execute("SELECT * FROM usuarios WHERE cpf=?", (cpf,))
    usuario = cursor.fetchone()  # agora retorna Row, então funciona no template

    return render_template("form_usuario.html", action="Editar", usuario=usuario)


@app.route("/usuarios/deletar/<cpf>")
def deletar_usuario_web(cpf):
    conexao = conection()
    deletar_usuario(conexao, cpf)
    flash("Usuário deletado!", "warning")
    return redirect(url_for("listar_usuarios_web"))



# ---- EMPRÉSTIMOS ----

@app.route("/emprestimos/finalizar", methods=["POST"])
def finalizar_emprestimo_web():
    conexao = conection()
    emprestimo_id = request.form["emprestimo_id"]  # <-- mesmo nome do input
    finalizar_emprestimo(conexao, emprestimo_id)
    flash("Empréstimo finalizado!", "info")
    return redirect(url_for("emprestimos_web"))


@app.route("/emprestimos", methods=["GET", "POST"])
def emprestimos_web():
    conexao = conection()
    cursor = conexao.cursor()

    # --- Cadastro de empréstimo ---
    if request.method == "POST":
        cpf = request.form["cpf"]
        isbn = request.form["isbn"]
        data_emprestimo = valida_data(request.form["data_emprestimo"])

        # Verifica se o livro já está emprestado
        cursor.execute("""
            SELECT * FROM emprestimos
            WHERE isbn = ? AND data_devolucao IS NULL
        """, (isbn,))
        if cursor.fetchone():
            flash("⚠️ Este livro já está emprestado!", "warning")
            return redirect(url_for("emprestimos_web"))

        # Inserir empréstimo
        cursor.execute("""
            INSERT INTO emprestimos (isbn, cpf, data_emprestimo)
            VALUES (?, ?, ?)
        """, (isbn, cpf, data_emprestimo))
        conexao.commit()
        flash("✅ Empréstimo cadastrado com sucesso!", "success")
        return redirect(url_for("emprestimos_web"))

    # --- GET: Listar empréstimos e preparar formulário ---
    conexao.row_factory = sqlite3.Row
    cursor = conexao.cursor()

    # Buscar empréstimos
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
            "id": row["id_emprestimo"],
            "isbn": row["isbn"],
            "cpf": row["cpf"],
            "data_emprestimo": row["data_emprestimo"],
            "data_devolucao": row["data_devolucao"],
            "usuario_nome": row["usuario_nome"],
            "livro_titulo": row["livro_titulo"],
            "finalizado": True if row["data_devolucao"] else False
        })

    # Buscar usuários e livros para o formulário
    usuarios = [{"cpf": u[0], "nome": u[1]} for u in listar_usuarios(conexao)]
    livros = [{"isbn": l[0], "titulo": l[1]} for l in listar_livros(conexao)]

    return render_template(
        "emprestimos.html",
        action="Cadastrar",
        usuarios=usuarios,
        livros=livros,
        emprestimos=emprestimos
    )


if __name__ == "__main__":
    app.run(debug=True)
