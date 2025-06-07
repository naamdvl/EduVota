from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from models.party_model import Party
from models.candidate_model import Candidate
from models.vote_model import Vote
import os
from datetime import datetime
from config.database import Database

admin_bp = Blueprint('admin', __name__)

# Configuración para guardar imágenes
UPLOAD_FOLDER = 'static/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@admin_bp.route('/parties', methods=['GET', 'POST'])
def manage_parties():
    party_model = Party()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%dT%H:%M')
        end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%dT%H:%M')
        
        try:
            party_model.create_party(name, description, start_date, end_date)
            flash('Partido creado exitosamente', 'success')
        except Exception as e:
            flash(f'Error al crear partido: {str(e)}', 'error')
    
    parties = party_model.get_all_parties()
    return render_template('admin/parties.html', parties=parties)

@admin_bp.route('/candidates', methods=['GET', 'POST'])
def manage_candidates():
    party_model = Party()
    candidate_model = Candidate()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        party_id = request.form['party_id']
        photo = None
        
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                filename = f"candidate_{datetime.now().timestamp()}.{file.filename.rsplit('.', 1)[1].lower()}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                photo = filename
        
        try:
            candidate_model.create_candidate(name, description, photo, party_id)
            flash('Candidato creado exitosamente', 'success')
        except Exception as e:
            flash(f'Error al crear candidato: {str(e)}', 'error')
    
    candidates = candidate_model.get_all_candidates_with_party()
    parties = party_model.get_all_parties()
    return render_template('admin/candidates.html', candidates=candidates, parties=parties)

@admin_bp.route('/party/edit/<int:party_id>', methods=['GET', 'POST'])
def edit_party(party_id):
    party_model = Party()
    
    if request.method == 'POST':
        # Procesar actualización del partido
        name = request.form['name']
        description = request.form['description']
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%dT%H:%M')
        end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%dT%H:%M')
        
        try:
            party_model.update_party(party_id, name, description, start_date, end_date)
            flash('Partido actualizado exitosamente', 'success')
            return redirect(url_for('admin.manage_parties'))
        except Exception as e:
            flash(f'Error al actualizar partido: {str(e)}', 'error')
    
    # Obtener datos del partido para mostrar en el formulario
    party = party_model.get_party_by_id(party_id)
    return render_template('admin/edit_party.html', party=party)

@admin_bp.route('/party/delete/<int:party_id>', methods=['POST'])
def delete_party(party_id):
    party_model = Party()
    try:
        party_model.delete_party(party_id)
        flash('Partido eliminado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar partido: {str(e)}', 'error')
    
    return redirect(url_for('admin.manage_parties'))

@admin_bp.route('/results')
def view_results():
    vote_model = Vote()
    results = vote_model.get_voting_results_by_party()
    return render_template('admin/results.html', results=results)

@admin_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    return render_template('admin/dashboard.html')

'''
@admin_bp.route('/generate-report')
def generate_report():
    # Lógica para generar reporte PDF (usar librería como ReportLab o WeasyPrint)
    flash('Reporte generado exitosamente', 'success')
    return redirect(url_for('admin.view_results'))
'''