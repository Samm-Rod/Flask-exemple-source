from datetime import datetime
from email.policy import default
from sqlalchemy.orm import backref
from app.extensions import db

user_roles = db.Table('user_roles',
    db.Column('user_id', db.Integer, db.ForeignKey('usuario.id'), primary_key=True),
    db.Column('roles_id', db.Integer, db.ForeignKey('role.id'), primary_key=True)
)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(128))
    ativo = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.now)
    ultimo_login = db.Column(db.DateTime)

    # Relacionamentos
    posts = db.relationship('Post', backref='autor', lazy='dynamic', cascade='all, delete-orphan')
    roles = db.relationship('Role', secondary=user_roles, backref='usuarios')

    def __repr__(self):
        return f'<Usuario {self.email}>'

    def tem_role(self, nome_role):
        return any(role.nome == nome_role for role in self.roles)

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'email': self.email,
            'ativo': self.ativo,
            'data_criacao': self.data_criacao.isoformat(),
            'total_posts': self.posts.count()
        }

class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), unique=True, nullable=False)
    descricao = db.Column(db.Text)

    def __repr__(self):
        return f'<Role {self.nome}>'


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    data_modificacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    publicado = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)

    # Foreign Keys
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'))

    # Relacionamentos
    comentarios = db.relationship('Comentario', backref='post', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Post {self.titulo}>'

    @property
    def resumo(self):
        return self.conteudo[:150] + '...' if len(self.conteudo) > 150 else self.conteudo


class Categoria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    descricao = db.Column(db.Text)
    cor = db.Column(db.String(7), default='#007bff')  # Hex color

    # Relacionamentos
    posts = db.relationship('Post', backref='categoria', lazy='dynamic')

    def __repr__(self):
        return f'<Categoria {self.nome}>'


class Comentario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    conteudo = db.Column(db.Text, nullable=False)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    aprovado = db.Column(db.Boolean, default=False)

    # Foreign Keys
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))

    def __repr__(self):
        return f'<Comentario {self.id}>'


# Modelo para arquivos
class Arquivo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_original = db.Column(db.String(255), nullable=False)
    nome_arquivo = db.Column(db.String(255), nullable=False)  # Nome único no servidor
    tamanho = db.Column(db.Integer)
    tipo_mime = db.Column(db.String(100))
    data_upload = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign Key
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))

    def __repr__(self):
        return f'<Arquivo {self.nome_original}>'