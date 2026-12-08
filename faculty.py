from datetime import datetime, timezone
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from flask_mail import Message
from app import db, mail
from models import Project, Audit, Student, StudentProjectMapping

app = Blueprint('faculty', __name__)

@login_required
@app.route('/faculty_dashboard')
def faculty_dashboard():
    # Fetch projects related to the faculty from the database
    # This is just a placeholder query; you should adjust it based on your database schema
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    if current_user.role.lower() != 'faculty':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    search_query = request.args.get("search", "").strip()
    if search_query:
        projects = Project.query.filter(Project.title.ilike(f"%{search_query}%"), Project.faculty_id == current_user.user_id).all()
        return render_template("faculty_dashboard.html", projects = projects)
    
    projects = Project.query.filter_by(faculty_id=current_user.user_id).all()
    return render_template('faculty_dashboard.html', projects=projects)

@login_required
@app.route('/show_project/<project_id>')
def show_project(project_id):
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    if current_user.role.lower() != 'faculty':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    project = Project.query.get(project_id)
    student_members = [Student.query.filter(Student.student_id == project.student_id).first()]
    other_members = StudentProjectMapping.query.filter(StudentProjectMapping.project_id == project_id).all()
    student_members += [Student.query.filter(Student.student_id == member.student_id).first() for member in other_members]
    return render_template('show_project.html', project=project, students = student_members)

@login_required
@app.route('/update_status/<project_id>', methods=['GET', 'POST'])
def update_status(project_id):
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    if current_user.role.lower() != 'faculty':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    current_status = Project.query.get(project_id).status
    if request.method == 'POST':
        new_status = request.form.get('newStatus')
        project = Project.query.get(project_id)
        project.status = new_status
        db.session.commit()
        log_audit_entry(project_id, new_status, current_user.user_id)
        send_status_update_email(project.submitter, new_status)
        return redirect(url_for('faculty.faculty_dashboard'))
    return render_template('update_status.html', project_id=project_id, current_status=current_status)

# Function to send confirmation email
def send_status_update_email(user, new_status):
    url = url_for('student.my_project', _external=True)
    msg = Message('Project Status Update', sender=current_app.config['MAIL_USERNAME'], recipients=[user.email])
    msg.body = f'Your Project status has been updated to {new_status}.\n\nClick the following link to view your project: {url}'
    # mail.send(msg)
    print(f'Email sent to {user.email} with status update: {new_status}')
    print(msg.body)

@login_required
@app.route('/grade_project/<project_id>', methods=['GET', 'POST'])
def grade_project(project_id):
    if current_user.is_authenticated == False:
        return redirect(url_for('authenticate.login'))
    if current_user.role.lower() != 'faculty':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    if request.method == 'POST':
        grade = request.form.get('grade')
        if not grade:
            flash('Grade cannot be empty', 'danger')
            return redirect(url_for('faculty.grade_project', project_id=project_id))
        project = Project.query.get(project_id)
        project.grade_points = grade
        db.session.commit()
        log_audit_entry(project_id, 'Completed', current_user.user_id)
        send_status_update_email(project.submitter, 'Completed')
        return redirect(url_for('faculty.faculty_dashboard'))
    return render_template('grade_project.html', project_id=project_id)

@app.route("/search_dashboard")
def search_projects_dashboard():
    """Returns project titles matching the search query for typeahead."""
    query = request.args.get("query", "").strip()

    if not query:
        return jsonify([])  # Return empty list if query is empty

    matching_projects = Project.query.filter(Project.title.ilike(f"%{query}%"), Project.faculty_id == current_user.user_id).limit(10).all()
    project_titles = [{"title": project.title} for project in matching_projects]

    return jsonify(project_titles)

def log_audit_entry(project_id, new_status, updated_by, reason=None):
    """Function to log audit entries when order status changes."""
    if reason != None:
        msg = reason
    elif new_status == 'Approved':
        msg = "Project has been approved."
    elif new_status=='Rejected':
        msg = "Project has been rejected."
    elif new_status=='Abstract Approval Pending':
        msg = "Project Abstract is pending approval." 
    elif new_status=='Abstract Approved':
        msg = "Project Abstract has been approved."
    elif new_status=='Abstarct Rejected':
        msg = "Project Abstract has been rejected. Please resubmit."
    elif new_status == "Under 1st Review":
        msg = "Project is under first review. Completion expected soon."
    elif new_status == "1st Review Completed":
        msg = "First review has been successfully completed."
    elif new_status == "Under 2nd Review":
        msg = "Project is under second review. Completion expected soon."
    elif new_status == "2nd Review Completed":
        msg = "Second review has been successfully completed."
    elif new_status == "Under Final Review":
        msg = "Project is under final review. Completion expected soon."
    elif new_status == "Final Review Completed":
        msg = "Final review has been successfully completed."
    elif new_status == "Pending Final Grading":
        msg = "Project is pending final grading."
    elif new_status == "Completed":
        msg = "Project has been successfully completed."
    else:
        msg = ''
    audit_entry = Audit(
        project_id=project_id,
        status=new_status,
        updated_at=datetime.now(timezone.utc),
        updated_by=updated_by,
        reason=msg
    )
    db.session.add(audit_entry)
    db.session.commit()