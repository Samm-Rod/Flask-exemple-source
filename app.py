import os
from app import create_app
from app.extensions import db
from app.models import Usuario, Post, Categoria, Role

app = create_app(os.environ.get('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Usuario': Usuario,
        'Post': Post,
        'Categoria': Categoria,
        'Role': Role
    }

if __name__ == '__main__':
    app.run(debug=True)