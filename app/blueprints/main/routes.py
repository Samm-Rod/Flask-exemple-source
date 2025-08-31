from flask import render_template, request, jsonify
from app.blueprints.main import main_bp
from app.models import Usuario, Post, Categoria
from app.extensions import db


@main_bp.route('/')
def index():

    page = request.args.get('page', 1, type=int)
    posts = Post.query.filter_by(publicado=True)\
        .order_by(Post.data_criacao.desc())\
        .paginate(
            page=page,
            per_page=5,
            error_out=False
        )

    categorias = Categoria.query.all()
    return render_template('index.html', posts=posts, categorias=categorias)


@main_bp.route('/post/<int:post_id>')
def post_detalhes(post_id):
    post = Post.query.get_or_404(post_id)


    #Incrementar views
    post.views += 1
    db.session.commit()

    # Post relacionados (mesma categoria)
    posts_relacionados = Post.query.filter(
        Post.categoria_id == post.categoria_id,
        Post.id != post.id,
        Post.publicado == True
    ).limit(3).all()

    return render_template('post.html', post=post, posts_relacionados=posts_relacionados)


@main_bp.route('/categoria/<int:categoria_id>')
def posts_categoria(categoria_id):
    categoria = Categoria.query.get_or_404(categoria_id)
    page = request.args.get('page', 1, type=int)

    posts = Post.query.filter_by(categoria_id=categoria_id, publicado=True)\
        .order_by(Post.data_criacao.desc())\
        .paginate(
            page=page,
            per_page=10,
            error_out=False
        )

    return render_template('categoria.html', categoria=categoria, posts=posts)


@main_bp.route('/api/posts')
def api_posts():
    posts = Post.query.filter_by(publicado=True).limit(10).all()
    return jsonify([{
        'id': p.id,
        'titulo': p.titulo,
        'resumo': p.resumo,
        'data':p.data_criacao.isoformat(),
        'autor': p.autor.nome
    }for p in posts])
