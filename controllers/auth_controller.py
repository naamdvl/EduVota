from flask import Blueprint, request, redirect, url_for, flash, session, render_template
from models.user_model import UserModel

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if not email or not password:
            flash('Por favor ingresa tu correo y contraseña', 'warning')
            return render_template('auth/login.html')
        
        user_model = UserModel()
        if user_model.verify_user(email, password):
            user = user_model.get_user_by_email(email)
            session.clear()
            session['user_id'] = user['id']
            session['user_name'] = user['nombre']
            session['user_role'] = user['rol']
            
            if user['rol'] == 'admin':
                session['user_role'] == 'admin'
                return redirect(url_for('admin.dashboard'))
            else:
                session['user_role'] == 'votante'
                return redirect(url_for('voter.dashboard'))
        else:
            flash('Credenciales incorrectas', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))