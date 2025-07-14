from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import List, Optional, Dict, Any
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.judges.models import ProjectJudge
from app.modules.submissions.submissionForProject.models import SubmissionForProject
from app.modules.submissions.submissionForModule.models import SubmissionForModule
from app.modules.submissions.submissionForSubmittal.models import SubmissionForSubmittal
from app.modules.users.models import User
from app.modules.users.services import get_user_by_id
from app.modules.projects.services import get_project_by_id

def get_project_solutions_dashboard(db: Session, project_id: int, user_id: int) -> Dict[str, Any]:
    """
    Get comprehensive project solutions dashboard
    Only project creators, assigned judges, and admins can view
    """
    # Verify the project exists and user has permission
    project = get_project_by_id(db, project_id)
    if not project:
        raise ValueError("Project not found")
    
    user = get_user_by_id(db, user_id)
    if not user:
        raise ValueError("User not found")
    
    # Check permissions
    is_project_creator = project.createdByUserId == user_id
    is_admin = user.role == "admin"
    is_assigned_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise ValueError("Access denied")
    
    # Get all project submissions
    project_submissions = db.query(SubmissionForProject).filter(
        SubmissionForProject.projectId == project_id
    ).order_by(desc(SubmissionForProject.createdAt)).all()
    
    # Get project modules
    modules = db.query(Module).filter(Module.projectId == project_id).all()
    
    # Build comprehensive dashboard data
    dashboard_data = {
        "project": {
            "id": project.id,
            "title": project.title,
            "description": project.description,
            "createdByUserId": project.createdByUserId,
            "createdAt": project.createdAt,
            "totalModules": len(modules)
        },
        "submissions": [],
        "statistics": {
            "totalSubmissions": len(project_submissions),
            "pendingReview": 0,
            "approved": 0,
            "rejected": 0,
            "uniqueSolvers": 0
        },
        "modules": []
    }
    
    # Process each submission
    solver_ids = set()
    for submission in project_submissions:
        solver = get_user_by_id(db, submission.userId)
        solver_ids.add(submission.userId)
        
        # Get module submissions for this project submission
        module_submissions = db.query(SubmissionForModule).filter(
            SubmissionForModule.submissionForProjectId == submission.id
        ).all()
        
        # Calculate submission progress
        total_modules = len(modules)
        completed_modules = len([ms for ms in module_submissions if ms.status in ["pending", "approved", "rejected"]])
        progress_percentage = (completed_modules / total_modules * 100) if total_modules > 0 else 0
        
        # Count statistics
        if submission.status == "pending":
            dashboard_data["statistics"]["pendingReview"] += 1
        elif submission.status == "approved":
            dashboard_data["statistics"]["approved"] += 1
        elif submission.status == "rejected":
            dashboard_data["statistics"]["rejected"] += 1
        
        submission_data = {
            "id": submission.id,
            "userId": submission.userId,
            "solver": {
                "id": solver.id if solver else None,
                "name": solver.name if solver else "Unknown",
                "userName": solver.userName if solver else "unknown",
                "photoUrl": solver.photoUrl if solver else None
            },
            "status": submission.status,
            "point": submission.point,
            "createdAt": submission.createdAt,
            "updatedAt": submission.updatedAt,
            "progress": {
                "completedModules": completed_modules,
                "totalModules": total_modules,
                "percentage": round(progress_percentage, 1)
            },
            "moduleSubmissions": []
        }
        
        # Add module submission details
        for module_submission in module_submissions:
            module = next((m for m in modules if m.id == module_submission.moduleId), None)
            
            module_data = {
                "id": module_submission.id,
                "moduleId": module_submission.moduleId,
                "moduleTitle": module.title if module else "Unknown",
                "status": module_submission.status,
                "point": module_submission.point,
                "maxPoints": module.points if module else 0,
                "createdAt": module_submission.createdAt,
                "updatedAt": module_submission.updatedAt
            }
            
            submission_data["moduleSubmissions"].append(module_data)
        
        dashboard_data["submissions"].append(submission_data)
    
    # Update unique solvers count
    dashboard_data["statistics"]["uniqueSolvers"] = len(solver_ids)
    
    # Add module information
    for module in modules:
        module_submissions_count = db.query(SubmissionForModule).filter(
            SubmissionForModule.moduleId == module.id
        ).count()
        
        dashboard_data["modules"].append({
            "id": module.id,
            "title": module.title,
            "description": module.description,
            "points": module.points,
            "submissionsCount": module_submissions_count
        })
    
    return dashboard_data

def get_submission_details(db: Session, submission_id: int, user_id: int) -> Dict[str, Any]:
    """
    Get detailed submission information for scoring
    Only project creators, assigned judges, and admins can view
    """
    # Get the submission
    submission = db.query(SubmissionForProject).filter(
        SubmissionForProject.id == submission_id
    ).first()
    
    if not submission:
        raise ValueError("Submission not found")
    
    # Verify permissions
    project = get_project_by_id(db, submission.projectId)
    user = get_user_by_id(db, user_id)
    
    is_project_creator = project.createdByUserId == user_id
    is_admin = user.role == "admin"
    is_assigned_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == submission.projectId,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise ValueError("Access denied")
    
    # Get solver information
    solver = get_user_by_id(db, submission.userId)
    
    # Get all module submissions
    module_submissions = db.query(SubmissionForModule).filter(
        SubmissionForModule.submissionForProjectId == submission.id
    ).all()
    
    # Get project modules
    modules = db.query(Module).filter(Module.projectId == submission.projectId).all()
    
    # Build detailed submission data
    submission_details = {
        "submission": {
            "id": submission.id,
            "projectId": submission.projectId,
            "userId": submission.userId,
            "status": submission.status,
            "point": submission.point,
            "createdAt": submission.createdAt,
            "updatedAt": submission.updatedAt
        },
        "project": {
            "id": project.id,
            "title": project.title,
            "description": project.description
        },
        "solver": {
            "id": solver.id if solver else None,
            "name": solver.name if solver else "Unknown",
            "userName": solver.userName if solver else "unknown",
            "photoUrl": solver.photoUrl if solver else None,
            "email": solver.email if solver else None
        },
        "moduleSubmissions": []
    }
    
    # Add detailed module submissions
    for module_submission in module_submissions:
        module = next((m for m in modules if m.id == module_submission.moduleId), None)
        
        # Get submittal submissions for this module
        submittal_submissions = db.query(SubmissionForSubmittal).filter(
            SubmissionForSubmittal.submissionForModuleId == module_submission.id
        ).all()
        
        module_data = {
            "id": module_submission.id,
            "moduleId": module_submission.moduleId,
            "moduleTitle": module.title if module else "Unknown",
            "moduleDescription": module.description if module else "",
            "status": module_submission.status,
            "point": module_submission.point,
            "maxPoints": module.points if module else 0,
            "createdAt": module_submission.createdAt,
            "updatedAt": module_submission.updatedAt,
            "submittalSubmissions": []
        }
        
        # Add submittal submissions
        for submittal_submission in submittal_submissions:
            submittal_data = {
                "id": submittal_submission.id,
                "submittalId": submittal_submission.submittalId,
                "submissionText": submittal_submission.submissionText,
                "submissionLink": submittal_submission.submissionLink,
                "submissionFile": submittal_submission.submissionFile,
                "createdAt": submittal_submission.createdAt,
                "updatedAt": submittal_submission.updatedAt
            }
            
            module_data["submittalSubmissions"].append(submittal_data)
        
        submission_details["moduleSubmissions"].append(module_data)
    
    return submission_details

def get_project_submission_statistics(db: Session, project_id: int, user_id: int) -> Dict[str, Any]:
    """
    Get project submission statistics
    Only project creators, assigned judges, and admins can view
    """
    # Verify permissions (same as dashboard)
    project = get_project_by_id(db, project_id)
    if not project:
        raise ValueError("Project not found")
    
    user = get_user_by_id(db, user_id)
    if not user:
        raise ValueError("User not found")
    
    is_project_creator = project.createdByUserId == user_id
    is_admin = user.role == "admin"
    is_assigned_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise ValueError("Access denied")
    
    # Get submission statistics
    total_submissions = db.query(SubmissionForProject).filter(
        SubmissionForProject.projectId == project_id
    ).count()
    
    pending_submissions = db.query(SubmissionForProject).filter(
        and_(
            SubmissionForProject.projectId == project_id,
            SubmissionForProject.status == "pending"
        )
    ).count()
    
    approved_submissions = db.query(SubmissionForProject).filter(
        and_(
            SubmissionForProject.projectId == project_id,
            SubmissionForProject.status == "approved"
        )
    ).count()
    
    rejected_submissions = db.query(SubmissionForProject).filter(
        and_(
            SubmissionForProject.projectId == project_id,
            SubmissionForProject.status == "rejected"
        )
    ).count()
    
    # Get unique solvers
    unique_solvers = db.query(SubmissionForProject.userId).filter(
        SubmissionForProject.projectId == project_id
    ).distinct().count()
    
    # Get average score
    submissions_with_points = db.query(SubmissionForProject).filter(
        and_(
            SubmissionForProject.projectId == project_id,
            SubmissionForProject.point.isnot(None),
            SubmissionForProject.point > 0
        )
    ).all()
    
    average_score = 0
    if submissions_with_points:
        total_points = sum(s.point for s in submissions_with_points)
        average_score = total_points / len(submissions_with_points)
    
    return {
        "totalSubmissions": total_submissions,
        "pendingSubmissions": pending_submissions,
        "approvedSubmissions": approved_submissions,
        "rejectedSubmissions": rejected_submissions,
        "uniqueSolvers": unique_solvers,
        "averageScore": round(average_score, 2)
    }
