from datetime import datetime, timezone
import posixpath
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from flask_mail import Message
from app import db, mail
from models import Category, Project, Faculty, Audit, Student, StudentProjectMapping

app = Blueprint("student",__name__)

@login_required
@app.route('/myProject', methods=['GET', 'POST'])
def my_project():
    if not current_user.is_authenticated:
        return redirect(url_for('authenticate.login'))
    
    if current_user.role.lower() != 'student':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    user_id = current_user.user_id
    # Query to check if the project already exists
    project = Project.query.filter_by(student_id=user_id).first()

    if not project:
        student_project_mapping = StudentProjectMapping.query.filter_by(student_id=user_id).first()
        if student_project_mapping:
            project = Project.query.get(student_project_mapping.project_id)
            if not project:
                return redirect(url_for('student.get_project'))
        else:
            return redirect(url_for('student.get_project'))
    student_members = [Student.query.filter(Student.student_id == project.student_id).first()]
    other_members = StudentProjectMapping.query.filter(StudentProjectMapping.project_id == project.project_id).all()
    student_members += [Student.query.filter(Student.student_id == member.student_id).first() for member in other_members]
    
    return render_template('my_project.html', project=project, students = student_members)

@login_required
@app.route('/get_project', methods=['GET', 'POST'])
def get_project():
    if current_user.role.lower() != 'student':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    user_id = current_user.user_id
    categories = db.session.query(Category).all() 
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        guide_id = request.form.get('guide_id')

        if not Faculty.query.get(guide_id):
            return render_template('submit_project.html',categories=categories, message={
                'icon': 'error',
                'title': 'Guide Id Not Exist',
                'text': 'Please Check your Guide Id and try again.',
                'button_text': 'OK'
            })
        
        department = current_user.department
        description = request.form.get('description')
        abstract = request.form.get('abstract')
        project_type = request.form.get('project_type')


        category = request.form.get('category')
        thumbnail = request.files.get('thumbnail')
        if thumbnail:
            image_path = posixpath.join('uploads', thumbnail.filename)
            thumbnail.save('static/'+image_path)
        else:
            return render_template('submit_project.html',categories=categories, message={
                'icon': 'error',
                'title': 'Error in Uploading Thumbnail',
                'text': 'Please upload a thumbnail and try again.',
                'button_text': 'OK'
            })
        
        new_project = Project(
                student_id=user_id,
                title=title,
                faculty_id=guide_id,
                department=department,
                description=description,
                abstract=abstract,
                category_id=category,
                project_type=project_type,
                thumbnail=image_path,
                status='Pending Approval',
                created_at=datetime.now(timezone.utc)
            )
        db.session.add(new_project)
        
        if project_type == "Group":
            try:
                student1_id = request.form.get('student1_id')
                if student1_id:
                    student1 = Student.query.get(student1_id)
                    if student1:
                        if student1_id == user_id:
                            db.session.rollback()
                            return render_template('submit_project.html', categories=categories, message={
                                'icon': 'error',
                                'title': 'Duplicate Student Id',
                                'text': 'Please Enter a unique Student Id and try again.',
                                'button_text': 'OK'
                            })
                        if Project.query.filter_by(student_id=student1_id).first() or StudentProjectMapping.query.filter_by(student_id=student1_id).first():
                            db.session.rollback()
                            return render_template('submit_project.html', categories=categories, message={
                                'icon': 'error',
                                'title': 'Already Submitted a Project',
                                'text': 'The student with the given id: '+str(student1_id)+' has already submitted a project. Please check the student id and try again.',
                                'button_text': 'OK'
                            })
                        else:
                            student1_mapping = StudentProjectMapping(
                                student_id=student1_id,
                                project_id=new_project.project_id
                            )

                    else:
                        db.session.rollback()
                        return render_template('submit_project.html', categories=categories, message={
                            'icon': 'error',
                            'title': 'Invalid Student Id: '+student1_id,
                            'text': 'Please Check your Student Id and try again.',
                            'button_text': 'OK'
                        })
                    
                student2_id = request.form.get('student2_id')
                if student2_id:
                    student2 = Student.query.get(student2_id)
                    if student2:
                        if student2_id == user_id:
                            db.session.rollback()
                            return render_template('submit_project.html', categories=categories, message={
                                'icon': 'error',
                                'title': 'Duplicate Student Id',
                                'text': 'Please Enter a unique Student Id and try again.',
                                'button_text': 'OK'
                            })
                        if Project.query.filter_by(student_id=student2_id).first() or StudentProjectMapping.query.filter_by(student_id=student2_id).first():
                            db.session.rollback()
                            return render_template('submit_project.html',categories=categories, message={
                                'icon': 'error',
                                'title': 'Already Submitted a Project',
                                'text': 'The student with the given id: '+str(student2_id)+' has already submitted a project. Please check the student id and try again.',
                                'button_text': 'OK'
                            })
                        else:
                            student2_mapping = StudentProjectMapping(
                                student_id=student2_id,
                                project_id=new_project.project_id
                            )

                    else:
                        db.session.rollback()
                        return render_template('submit_project.html',categories=categories, message={
                            'icon': 'error',
                            'title': 'Invalid Student Id: '+student2_id,
                            'text': 'Please Check your Student Id and try again.',
                            'button_text': 'OK'
                        })
                    
                student3_id = request.form.get('student3_id')
                if student3_id:
                    student3 = Student.query.get(student3_id)
                    if student3:
                        if student3_id == user_id:
                            db.session.rollback()
                            return render_template('submit_project.html', categories=categories, message={
                                'icon': 'error',
                                'title': 'Duplicate Student Id',
                                'text': 'Please Enter a unique Student Id and try again.',
                                'button_text': 'OK'
                            })
                        if Project.query.filter_by(student_id=student3_id).first() or StudentProjectMapping.query.filter_by(student_id=student3_id).first():
                            db.session.rollback()
                            return render_template('submit_project.html',categories=categories, message={
                                'icon': 'error',
                                'title': 'Already Submitted a Project',
                                'text': 'The student with the given id: '+str(student3_id)+' has already submitted a project. Please check the student id and try again.',
                                'button_text': 'OK'
                            })
                        else:
                            student3_mapping = StudentProjectMapping(
                                student_id=student3_id,
                                project_id=new_project.project_id
                            )
                    else:
                        db.session.rollback()
                        return render_template('submit_project.html', categories=categories, message={
                            'icon': 'error',
                            'title': 'Invalid Student Id: '+student3_id,
                            'text': 'Please Check your Student Id and try again.',
                            'button_text': 'OK'
                        })
                if student1_id:
                    if student1_id == student2_id or student1_id == student3_id:
                        db.session.rollback()
                        return render_template('submit_project.html', categories=categories, message={
                            'icon': 'error',
                            'title': 'Duplicate Student Id',
                            'text': 'Please Enter a unique Student Id and try again.',
                            'button_text': 'OK'
                        })
                    db.session.add(student1_mapping)
                if student2_id:
                    if student2_id == student3_id:
                        db.session.rollback()
                        return render_template('submit_project.html', categories=categories, message={
                            'icon': 'error',
                            'title': 'Duplicate Student Id',
                            'text': 'Please Enter a unique Student Id and try again.',
                            'button_text': 'OK'
                        })
                    db.session.add(student2_mapping)
                if student3_id:
                    db.session.add(student3_mapping)
                
            except Exception:
                db.session.rollback()
                return render_template('submit_project.html',categories=categories, message={
                    'icon': 'error',
                    'title': 'Invalid Student Id',
                    'text': 'Please Enter a valid Student Id and try again.',
                    'button_text': 'OK'
                }) 

        db.session.commit()

        audit_log = Audit(
            project_id=new_project.project_id,
            status=new_project.status,
            updated_by=user_id,
            updated_at=datetime.now(timezone.utc),
            reason='Project submitted for approval'
        )
        db.session.add(audit_log)
        db.session.commit()
        send_project_submit_email(new_project.reviewer, new_project.project_id, title, current_user.name)
        flash('Project submitted successfully.', 'success')

        return redirect(url_for('student.my_project'))
    
    return render_template('submit_project.html', categories=categories)

def send_project_submit_email(user, project_id, project_title, student_name):
    if user:
        url = url_for('faculty.show_project',project_id = project_id, _external=True)
        msg = Message('Project Requires Acceptance', sender=current_app.config['MAIL_USERNAME'], recipients=[user.email])
        msg.body = f'{student_name} has submitted a project titled {project_title} for your approval.\n\nClick the following link to view the project: {url}\n\nNote: Approve Project only if you are the guide for the project. If you are not the guide, please inform it to the admin.'
        # mail.send(msg)
        print(msg.body)

@login_required
@app.route('/update_project/<project_id>', methods=['GET', 'POST'])
def update_project(project_id):
    if current_user.role.lower() != 'student':
        return jsonify({'error':'Unauthorized access, you do not have access'}), 403
    project = Project.query.get(project_id)
    categories = db.session.query(Category).all() 
    if request.method == 'POST':
        # Get form data
        project.title = request.form.get('title')
        project.description = request.form.get('description')
        project.abstract = request.form.get('abstract')
        project.category_id = request.form.get('category')
        thumbnail= request.files.get('thumbnail')
        if thumbnail:
            image_path = posixpath.join('uploads', thumbnail.filename)
            thumbnail.save('static/'+image_path)
            project.thumbnail = image_path
        db.session.commit()
        flash('Project updated successfully.', 'success')

        return redirect(url_for('student.my_project'))
    
    return render_template('update_project.html', project=project, categories=categories)
