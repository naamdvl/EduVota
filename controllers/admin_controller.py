from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from werkzeug.utils import secure_filename
from models.party_model import Party
from models.candidate_model import Candidate
from models.vote_model import Vote
import os
from datetime import datetime
from config.database import Database
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
from flask import Response
from utils.image_utils import save_resized_image, allowed_extension

admin_bp = Blueprint('admin', __name__)

# Configuración para guardar imágenes
UPLOAD_FOLDER = 'static/images/candidates'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@admin_bp.route('/parties', methods=['GET', 'POST'])
def manage_parties():
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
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
    
    all_parties = party_model.get_all_parties()
    return render_template('admin/parties.html', parties=all_parties)

@admin_bp.route('/candidates', methods=['GET', 'POST'])
def manage_candidates():
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    party_model = Party()
    candidate_model = Candidate()
    
    if request.method == 'POST':
        if not all(key in request.form for key in ['name', 'description', 'party_id']):
            flash('Faltan campos requeridos en el formulario', 'error')
            return redirect(request.url)
        
        try:
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            party_id = request.form.get('party_id', type=int)
            
            if not name or not party_id:
                flash('Nombre y partido son campos obligatorios', 'error')
                return redirect(request.url)
            
            photo = None
            
            if 'photo' in request.files:
                file = request.files['photo']
                if file and file.filename != '' and allowed_extension(file.filename):
                    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"candidate_{timestamp}.{ext}"
                    secure_name = secure_filename(filename)
                    # Guardar imagen redimensionada usando Pillow
                    try:
                        save_resized_image(file, UPLOAD_FOLDER, filename=secure_name)
                        photo = secure_name
                    except Exception as e:
                        flash(f'Error al procesar la imagen: {e}', 'error')
                        return redirect(request.url)

            candidate_model.create_candidate(
                name=name,
                description=description,
                photo=photo,
                party_id=party_id
            )
            flash('Candidato creado exitosamente', 'success')
            return redirect(url_for('admin.manage_candidates'))
            
        except Exception as e:
            flash(f'Error al crear candidato: {str(e)}', 'error')
    
    candidates = candidate_model.get_all_candidates_with_party()
    parties = party_model.get_all_parties()
    return render_template('admin/candidates.html', 
                         candidates=candidates, 
                         parties=parties)

@admin_bp.route('/party/edit/<int:party_id>', methods=['GET', 'POST'])
def edit_party(party_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    party_model = Party()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%dT%H:%M')
        end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%dT%H:%M')
        
        try:
            if party_model.update_party(party_id, name, description, start_date, end_date):
                flash('Partido actualizado exitosamente', 'success')
            else:
                flash('Error al actualizar partido', 'error')
            return redirect(url_for('admin.manage_parties'))
        except Exception as e:
            flash(f'Error al actualizar partido: {str(e)}', 'error')
    
    party = party_model.get_party_by_id(party_id)
    return render_template('admin/edit_party.html', party=party)

@admin_bp.route('/party/delete/<int:party_id>', methods=['POST'])
def delete_party(party_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    party_model = Party()
    try:
        if party_model.delete_party(party_id):
            flash('Partido eliminado exitosamente', 'success')
        else:
            flash('Error al eliminar partido', 'error')
    except Exception as e:
        flash(f'Error al eliminar partido: {str(e)}', 'error')
    
    return redirect(url_for('admin.manage_parties'))

@admin_bp.route('/results')
def view_results():
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    vote_model = Vote()
    results = vote_model.get_voting_results()
    return render_template('admin/results.html', results=results)

@admin_bp.route('/results/export/pdf/<partido_nombre>')
def export_party_results_pdf(partido_nombre):
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))

    vote_model = Vote()
    results = vote_model.get_voting_results()
    # Buscar el partido por nombre
    party_result = next((r for r in results if r['partido'] == partido_nombre), None)
    if not party_result:
        flash('No se encontraron resultados para este partido', 'error')
        return redirect(url_for('admin.view_results'))

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Título
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, height - 50, f"Resultados de {partido_nombre}")

    # Encabezado de tabla
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, height - 90, "Candidato")
    p.drawString(300, height - 90, "Votos")

    # Datos
    y = height - 120
    p.setFont("Helvetica", 12)
    for c in party_result['candidates']:
        p.drawString(50, y, c['nombre'])
        p.drawString(300, y, str(c['votos']))
        y -= 25

    p.showPage()
    p.save()
    buffer.seek(0)

    filename = f"resultados_{partido_nombre}.pdf"
    return Response(buffer, mimetype='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename={filename}'})

@admin_bp.route('/dashboard')
def dashboard():
    """Muestra el dashboard con partidos activos"""
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    party_model = Party()
    candidate_model = Candidate()
    try:
        # Obtener partidos activos
        all_parties = party_model.get_all_parties()
        candidates = candidate_model.get_all_candidates()
        # Enriquecer cada partido con candidate_count y candidate_names
        for party in all_parties:
            party_candidates = [c for c in candidates if c['partido_id'] == party['id']]
            party['candidate_count'] = len(party_candidates)
            party['candidate_names'] = ', '.join([c['nombre'] for c in party_candidates]) if party_candidates else 'Sin candidatos'
        return render_template('admin/dashboard.html', parties=all_parties)
    except Exception as e:
        flash(f'Error al cargar el dashboard: {str(e)}', 'error')
        return render_template('admin/dashboard.html', parties=[])

@admin_bp.route('/candidate/edit/<int:candidate_id>', methods=['GET', 'POST'])
def edit_candidate(candidate_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    candidate_model = Candidate()
    party_model = Party()
    
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            party_id = request.form.get('party_id', type=int)
            photo = None
            
            if 'photo' in request.files:
                file = request.files['photo']
                if file and file.filename != '' and allowed_extension(file.filename):
                    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"candidate_{timestamp}.{ext}"
                    secure_name = secure_filename(filename)
                    try:
                        save_resized_image(file, UPLOAD_FOLDER, filename=secure_name)
                        photo = secure_name
                    except Exception as e:
                        flash(f'Error al procesar la imagen: {e}', 'error')
                        return redirect(request.url)
            
            candidate_model.update_candidate(
                candidate_id=candidate_id,
                name=name,
                description=description,
                photo=photo,
                party_id=party_id
            )
            flash('Candidato actualizado exitosamente', 'success')
            return redirect(url_for('admin.manage_candidates'))
            
        except Exception as e:
            flash(f'Error al actualizar candidato: {str(e)}', 'error')
    
    candidate = candidate_model.get_candidate_by_id(candidate_id)
    parties = party_model.get_all_parties()
    return render_template('admin/edit_candidate.html', 
                         candidate=candidate,
                         parties=parties)

@admin_bp.route('/candidate/delete/<int:candidate_id>', methods=['POST'])
def delete_candidate(candidate_id):
    if 'user_id' not in session or session['user_role'] != 'admin':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    candidate_model = Candidate()
    try:
        candidate_model.delete_candidate(candidate_id)
        flash('Candidato eliminado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al eliminar candidato: {str(e)}', 'error')
    
    return redirect(url_for('admin.manage_candidates'))

# Resto del código comentado permanece igual...