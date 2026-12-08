from datetime import datetime, timedelta, timezone
import os
import posixpath
import random
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
import requests
from app import db
from models import Category, User, Project, Faculty, Audit, StudentProjectMapping, Student

app = Blueprint("projects",__name__)

@app.route('/all_projects', methods=['GET'])
@login_required
def all_projects():
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    """Displays projects grouped by category or filtered based on search."""
    search_query = request.args.get("search", "").strip()
    if search_query:
        projects = Project.query.filter(Project.title.ilike(f"%{search_query}%")).all()
        return render_template("projects_homepage.html", projects_by_category={"Search Results": projects}, user=current_user)
    """Fetch and display all projects grouped by category."""
    
    projects = Project.query.all()

    # Group projects by category
    projects_by_category = {}
    for project in projects:
        if project.category.category_name not in projects_by_category:
            projects_by_category[project.category.category_name] = []
        projects_by_category[project.category.category_name].append(project)

    return render_template("projects_homepage.html", projects_by_category=projects_by_category, user=current_user)

@login_required
@app.route('/view_project/<project_id>')
def view_project(project_id):
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    project = Project.query.get(project_id)
    if project is None:
        return jsonify({'error':'Project not found'}), 404
    if project.student_id != current_user.user_id or project.faculty_id != current_user.user_id:
        is_mapped = StudentProjectMapping.query.filter(StudentProjectMapping.student_id==current_user.user_id, StudentProjectMapping.project_id==project_id).first() is not None
    else:
        is_mapped = False
    student_members = [Student.query.filter(Student.student_id == project.student_id).first()]
    other_members = StudentProjectMapping.query.filter(StudentProjectMapping.project_id == project_id).all()
    student_members += [Student.query.filter(Student.student_id == member.student_id).first() for member in other_members]
    return render_template('view_project.html', project=project, user=current_user, is_mapped=is_mapped, students=student_members)

@app.route("/search")
def search_projects():
    """Returns project titles matching the search query for typeahead."""
    query = request.args.get("query", "").strip()

    if not query:
        return jsonify([])  # Return empty list if query is empty

    matching_projects = Project.query.filter(Project.title.ilike(f"%{query}%")).limit(10).all()
    project_titles = [{"title": project.title} for project in matching_projects]

    return jsonify(project_titles) 

@app.route('/status_updates/<int:project_id>', methods=['GET'])
@login_required
def status_update_timeline(project_id):
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    """Displays status update timeline for a project."""
    project = Project.query.get(project_id)
    if project is None:
        return jsonify({'error':'Project not found'}), 404
    if project.student_id != current_user.user_id and project.faculty_id != current_user.user_id:
        is_mapped = StudentProjectMapping.query.filter(StudentProjectMapping.student_id==str(current_user.user_id), StudentProjectMapping.project_id==project_id).first() is not None
    else:
        is_mapped = False
    if not (project.faculty_id == current_user.user_id or project.student_id == current_user.user_id or is_mapped):
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    
    history = sorted(Audit.query.filter(Audit.project_id==project_id).all(), key=lambda x:x.updated_at)
    
    return render_template('status_update_timeline.html', history=history)
