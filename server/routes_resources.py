from flask import Blueprint, request, jsonify
from server.config import db
from server.models import Note
from flask_jwt_extended import jwt_required, get_jwt_identity

resources_bp = Blueprint('resources', __name__)

@resources_bp.route('/notes', methods=['GET'])
@jwt_required()
def get_notes():
    current_user_id = int(get_jwt_identity())
    
    # Target Pagination values from request arguments (Defaulting to Page 1, 5 items per page)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    
    # Filter records by active user identity only
    notes_pagination = Note.query.filter_by(user_id=current_user_id).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        "notes": [note.to_dict() for note in notes_pagination.items],
        "total": notes_pagination.total,
        "page": notes_pagination.page,
        "pages": notes_pagination.pages
    }), 200

@resources_bp.route('/notes', methods=['POST'])
@jwt_required()
def create_note():
    current_user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    
    if "title" not in data or "content" not in data:
        return jsonify({"error": "Title and content required"}), 400
        
    new_note = Note(
        title=data['title'],
        content=data['content'],
        category=data.get('category', 'General'),
        is_pinned=data.get('is_pinned', False),
        user_id=current_user_id
    )
    db.session.add(new_note)
    db.session.commit()
    return jsonify(new_note.to_dict()), 201

@resources_bp.route('/notes/<int:note_id>', methods=['GET', 'PATCH', 'DELETE'])
@jwt_required()
def handle_note(note_id):
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
    
    if not note:
        return jsonify({"error": "Resource not found or unauthorized access"}), 404

    if request.method == 'GET':
        return jsonify(note.to_dict()), 200

    elif request.method == 'PATCH':
        data = request.get_json() or {}
        if "title" in data: note.title = data["title"]
        if "content" in data: note.content = data["content"]
        if "category" in data: note.category = data["category"]
        if "is_pinned" in data: note.is_pinned = data["is_pinned"]
        
        db.session.commit()
        return jsonify(note.to_dict()), 200

    elif request.method == 'DELETE':
        db.session.delete(note)
        db.session.commit()
        return jsonify({"message": "Note successfully dropped"}), 200