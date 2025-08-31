from flask import render_template, request, redirect, url_for, flash, jsonify, session
from app.blueprints.admin import admin_bp
from app.blueprints.auth.routes import login_required
from app.models import Usuario, Post, Categoria, Arquivo
from app.extensions import db
from datetime import datetime, timedelta

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))


        usuario = Usuario.query.get(session['user_id'])
        if not usuario.tem_role('admin'):
            flash('Acesso negado! Área restrita para administradores.','error')
            return redirect(url_for('main.index'))

        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():

    total_usuarios = Usuario.query.count()
    usuarios_ativos = Usuario.query.filter_by(ativo=True).count()
    total_posts = Post.query.count()
    posts_publicados = Post.query.filter_by(publicado=True).count()

    uma_semana_atras = datetime.now() - timedelta(days=7)
    usuarios_recentes = Usuario.query.filter(
        Usuario.data_criacao >= uma_semana_atras
    ).count()

    posts_populares = Post.query.order_by(Post.views.desc()).limit(5).all()

    return render_template('admin/dashboard.html',
                           total_usuarios=total_usuarios,
                           usuarios_ativos=usuarios_ativos,
                           total_posts=total_posts,
                           posts_publicados=posts_publicados,
                           usuarios_recentes=usuarios_recentes,
                           posts_populares=posts_populares
                           )

@admin_bp.route('/usuarios')
@login_required
@admin_required
def listar_usuarios():
    page = request.args.get('page', 1, type=int)
    busca = request.args.get('busca', '')

    query = Usuario.query

    if busca:
        query = query.filter(
            db.or_(
                Usuario.nome.contains(busca),
                Usuario.email.contains(busca)
            )
        )

    usuarios = query.order_by(Usuario.data_criacao.desc())\
        .paginate(
            page=page,
            per_page=20,
            error_out=False
        )

    return render_template('admin/usuarios.html', usuarios=usuarios, busca=busca)

@admin_bp.route('/usuario/<int:user_id>/toggle')
@login_required
@admin_required
def toggle_usuario(user_id):
    usuario = Usuario.query.get_or_404(user_id)
    usuario.ativo = not usuario.ativo
    db.session.commit()

    status = 'ativado' if usuario.ativo else 'desativado'
    flash(f'Usuario {usuario.nome} foi {status}!','success')

    return redirect(url_for('admin.listar_usuarios'))

@admin_bp.route('/posts')
@login_required
@admin_required
def listar_posts():
    posts = Post.query.order_by(Post.data_criacao.desc()).all()
    return render_template('admin/posts.html', posts=posts)






