from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.blueprints.auth import auth_bp
from app.models import Usuario, Role
from app.extensions import db

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.senha_hash, senha):
            session['user_id'] = usuario.id
            session['user_name'] = usuario.nome
            flash('Login realizado com sucesso!', 'sucess')
            return redirect(url_for('main.index'))
        else:
            flash('Email ou senha inválidos!', 'error')
    return render_template('auth/login.html')


@auth_bp.route('/registro', methods=['GET','POST'])
def registro():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']

        if Usuario.query.filter_by(email=email).first():
            flash('Email já cadastrado!', 'error')
            return render_template('auth/registro.html')

        usuario = Usuario(
            nome=nome,
            email=email,
            senha_hash=generate_password_hash(senha)
        )

        role_user = Role.query.filter_by(nome='user').first()
        if role_user:
            usuario.roles.append(role_user)

        db.session.add(usuario)
        db.session.commit()

        flash('Registro realizado com sucesso !', 'sucesso')
        return redirect(url_for('auth.login'))

    return render_template('auth/registro.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Logout realizado com sucesso!','info')
    return redirect(url_for('main.index'))

# Decorator para verificar login
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa estar logado para acessar esta página.','warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

# Contxt processor para templates
@auth_bp.app_context_processor
def inject_user():
    if 'user_id' in session:
        usuario = Usuario.query.get(session['user_id'])
        return {'current_user': usuario}
    return {'current_user': None}
