from flask import Flask, render_template, session
from config.database import Database

app = Flask(__name__)
app.config['SECRET_KEY'] = 'una-clave-secreta-muy-segura-aqui'


@app.context_processor
def inject_user_type():
    return dict(user_type=session.get('user_role'))

# Configuración de la base de datos
db = Database()

# Registrar blueprints
from controllers.auth_controller import auth_bp
from controllers.admin_controller import admin_bp
from controllers.voter_controller import voter_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(voter_bp, url_prefix='/voter')

@app.route('/')
def home():
    return render_template('home.html')

if __name__ == '__main__':
    app.run(debug=True)