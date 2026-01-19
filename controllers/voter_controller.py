from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from models.party_model import Party
from models.candidate_model import Candidate
from models.vote_model import Vote
from datetime import datetime

voter_bp = Blueprint('voter', __name__)

@voter_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session['user_role'] != 'votante':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    party_model = Party()
    all_parties = party_model.get_all_parties()
    
    return render_template('voter/dashboard.html', parties=all_parties)

@voter_bp.route('/vote/<int:party_id>', methods=['GET', 'POST'])
def vote(party_id):
    if 'user_id' not in session or session['user_role'] != 'votante':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('auth.login'))
    
    candidate_model = Candidate()
    party_model = Party()
    vote_model = Vote()
    
    # Verificar si el usuario ya votó en este partido
    if vote_model.has_user_voted(session['user_id'], party_id):
        flash('Ya has votado en esta elección', 'warning')
        return redirect(url_for('voter.dashboard'))
    
    # Verificar si el partido está activo
    party = party_model.get_party_by_id(party_id)
    # Depuración: imprimir el objeto party para entender su contenido/tipos
    try:
        print(f"DEBUG: party for id={party_id}: {party}")
    except Exception:
        pass

    # Comprobar existencia primero
    if not party:
        flash('La elección solicitada no existe (puede haber sido eliminada)', 'error')
        return redirect(url_for('voter.dashboard'))

    # Asegurar que las fechas existen y son comparables
    inicio = party.get('fecha_inicio')
    fin = party.get('fecha_fin')
    now = datetime.now()

    # Validar tipos
    if inicio is None or fin is None:
        flash('La configuración de fechas de la elección es inválida', 'error')
        return redirect(url_for('voter.dashboard'))

    try:
        if now < inicio:
            flash('La elección todavía no ha comenzado', 'error')
            return redirect(url_for('voter.dashboard'))
        if now > fin:
            flash('La elección ya ha finalizado', 'error')
            return redirect(url_for('voter.dashboard'))
    except TypeError:
        # En caso de tipos incompatibles (todavía), mostrar info para depuración
        flash('Error al comparar fechas de la elección (tipos inválidos)', 'error')
        print(f"TypeError comparing dates: inicio={inicio} ({type(inicio)}), fin={fin} ({type(fin)}), now={now}")
        return redirect(url_for('voter.dashboard'))
    
    candidates = candidate_model.get_candidates_by_party(party_id)
    
    if request.method == 'POST':
        candidate_id = request.form.get('candidate_id')
        
        if not candidate_id:
            flash('Debes seleccionar un candidato', 'error')
            return redirect(url_for('voter.vote', party_id=party_id))
        
        try:
            vote_model.register_vote(session['user_id'], candidate_id, party_id)
            flash('¡Tu voto ha sido registrado exitosamente!', 'success')
            return redirect(url_for('voter.dashboard'))
        except Exception as e:
            flash(f'Error al registrar voto: {str(e)}', 'error')
    
    return render_template('voter/vote.html', candidates=candidates, party=party)