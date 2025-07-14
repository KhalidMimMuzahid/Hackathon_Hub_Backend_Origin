from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional, Dict, Any
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.judges.models import ProjectJudge
from app.modules.submissions.submissionForProject.models import SubmissionForProject
from app.modules.submissions.submissionForModule.models import SubmissionForModule
from app.modules.users.models import User
from app.modules.users.services import get_user_by_id
from app.modules.projects.services import get_project_by_id
from app.modules.users.relatedEntities.pointTransactions.models import PointTransaction, TransactionType, TransactionStatus
from app.modules.leaderboard.models import LeaderboardEntry

def score_module_submission(
    db: Session, 
    module_submission_id: int, 
    points: int, 
    judge_user_id: int,
    feedback: Optional[str] = None
) -> Dict[str, Any]:
    """
    Score a module submission
    Only assigned judges and project creators can score
    """
    # Get the module submission
    module_submission = db.query(SubmissionForModule).filter(
        SubmissionForModule.id == module_submission_id
    ).first()
    
    if not module_submission:
        raise ValueError("Module submission not found")
    
    # Get the project submission
    project_submission = db.query(SubmissionForProject).filter(
        SubmissionForProject.id == module_submission.submissionForProjectId
    ).first()
    
    if not project_submission:
        raise ValueError("Project submission not found")
    
    # Get the module to check max points
    module = db.query(Module).filter(Module.id == module_submission.moduleId).first()
    if not module:
        raise ValueError("Module not found")
    
    # Validate points
    if points < 0:
        raise ValueError("Points cannot be negative")
    if points > module.points:
        raise ValueError(f"Points cannot exceed maximum of {module.points}")
    
    # Verify judge permissions
    project = get_project_by_id(db, project_submission.projectId)
    judge_user = get_user_by_id(db, judge_user_id)
    
    is_project_creator = project.createdByUserId == judge_user_id
    is_admin = judge_user.role == "admin"
    is_assigned_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_submission.projectId,
            ProjectJudge.judgeUserId == judge_user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True,
            ProjectJudge.canScoreModules == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise ValueError("Access denied: You don't have permission to score this submission")
    
    # Store previous points for transaction tracking
    previous_module_points = module_submission.point or 0
    previous_project_points = project_submission.point or 0
    
    # Update module submission score
    module_submission.point = points
    module_submission.status = "approved" if points > 0 else "rejected"
    
    # Calculate new project total
    # Get all module submissions for this project submission
    all_module_submissions = db.query(SubmissionForModule).filter(
        SubmissionForModule.submissionForProjectId == project_submission.id
    ).all()
    
    # Calculate total project points
    total_project_points = sum(ms.point or 0 for ms in all_module_submissions)
    project_submission.point = total_project_points
    
    # Update project submission status based on module completion
    completed_modules = len([ms for ms in all_module_submissions if ms.status in ["approved", "rejected"]])
    total_modules = db.query(Module).filter(Module.projectId == project_submission.projectId).count()
    
    if completed_modules == total_modules:
        # All modules scored, determine final status
        if total_project_points > 0:
            project_submission.status = "approved"
        else:
            project_submission.status = "rejected"
    else:
        project_submission.status = "pending"
    
    # Create point transaction for the difference
    points_difference = points - previous_module_points
    if points_difference != 0:
        # Get user's current points
        solver = get_user_by_id(db, project_submission.userId)
        previous_balance = solver.points or 0
        new_balance = previous_balance + points_difference
        
        # Create transaction
        transaction = PointTransaction(
            userId=project_submission.userId,
            points=points_difference,
            transactionType=TransactionType.module_completion,
            status=TransactionStatus.completed,
            projectId=project_submission.projectId,
            moduleId=module_submission.moduleId,
            submissionForProjectId=project_submission.id,
            submissionForModuleId=module_submission.id,
            description=f"Module '{module.title}' scored {points} points" + (f" - {feedback}" if feedback else ""),
            awardedByUserId=judge_user_id,
            previousBalance=previous_balance,
            newBalance=new_balance
        )
        
        db.add(transaction)
        
        # Update user's total points
        solver.points = new_balance
        
        # Update leaderboard entry
        leaderboard_entry = db.query(LeaderboardEntry).filter(
            LeaderboardEntry.userId == project_submission.userId
        ).first()
        
        if not leaderboard_entry:
            # Create new leaderboard entry
            leaderboard_entry = LeaderboardEntry(
                userId=project_submission.userId,
                totalPoints=new_balance,
                moduleCompletionPoints=points_difference if points_difference > 0 else 0,
                modulesCompleted=1 if module_submission.status == "approved" else 0
            )
            db.add(leaderboard_entry)
        else:
            # Update existing entry
            leaderboard_entry.totalPoints = new_balance
            if points_difference > 0:
                leaderboard_entry.moduleCompletionPoints += points_difference
            if module_submission.status == "approved" and previous_module_points == 0:
                leaderboard_entry.modulesCompleted += 1
    
    # Commit all changes
    db.commit()
    db.refresh(module_submission)
    db.refresh(project_submission)
    
    return {
        "moduleSubmission": {
            "id": module_submission.id,
            "moduleId": module_submission.moduleId,
            "status": module_submission.status,
            "point": module_submission.point,
            "maxPoints": module.points,
            "updatedAt": module_submission.updatedAt
        },
        "projectSubmission": {
            "id": project_submission.id,
            "status": project_submission.status,
            "point": project_submission.point,
            "updatedAt": project_submission.updatedAt
        },
        "pointsAwarded": points_difference,
        "feedback": feedback
    }

def get_module_submission_for_scoring(db: Session, module_submission_id: int, user_id: int) -> Dict[str, Any]:
    """
    Get module submission details for scoring interface
    Only assigned judges and project creators can view
    """
    # Get the module submission
    module_submission = db.query(SubmissionForModule).filter(
        SubmissionForModule.id == module_submission_id
    ).first()
    
    if not module_submission:
        raise ValueError("Module submission not found")
    
    # Get related data
    project_submission = db.query(SubmissionForProject).filter(
        SubmissionForProject.id == module_submission.submissionForProjectId
    ).first()
    
    module = db.query(Module).filter(Module.id == module_submission.moduleId).first()
    project = get_project_by_id(db, project_submission.projectId)
    solver = get_user_by_id(db, project_submission.userId)
    
    # Verify permissions
    user = get_user_by_id(db, user_id)
    is_project_creator = project.createdByUserId == user_id
    is_admin = user.role == "admin"
    is_assigned_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_submission.projectId,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise ValueError("Access denied")
    
    # Get submittal submissions for this module
    from app.modules.submissions.submissionForSubmittal.models import SubmissionForSubmittal
    submittal_submissions = db.query(SubmissionForSubmittal).filter(
        SubmissionForSubmittal.submissionForModuleId == module_submission.id
    ).all()
    
    # Get module requirements and submittals
    from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.models import Requirement
    from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
    
    requirements = db.query(Requirement).filter(Requirement.moduleId == module.id).all()
    submittals = db.query(Submittal).filter(Submittal.moduleId == module.id).all()
    
    return {
        "moduleSubmission": {
            "id": module_submission.id,
            "moduleId": module_submission.moduleId,
            "status": module_submission.status,
            "point": module_submission.point,
            "createdAt": module_submission.createdAt,
            "updatedAt": module_submission.updatedAt
        },
        "module": {
            "id": module.id,
            "title": module.title,
            "description": module.description,
            "points": module.points
        },
        "project": {
            "id": project.id,
            "title": project.title,
            "description": project.description
        },
        "solver": {
            "id": solver.id,
            "name": solver.name,
            "userName": solver.userName,
            "photoUrl": solver.photoUrl
        },
        "requirements": [
            {
                "id": req.id,
                "title": req.title,
                "description": req.description,
                "type": req.type,
                "fileUrl": req.fileUrl
            } for req in requirements
        ],
        "submittals": [
            {
                "id": sub.id,
                "title": sub.title,
                "type": sub.type,
                "requirementNo": sub.requirementNo
            } for sub in submittals
        ],
        "submittalSubmissions": [
            {
                "id": ss.id,
                "submittalId": ss.submittalId,
                "submissionText": ss.submissionText,
                "submissionLink": ss.submissionLink,
                "submissionFile": ss.submissionFile,
                "createdAt": ss.createdAt
            } for ss in submittal_submissions
        ]
    }

def bulk_score_project_submission(
    db: Session,
    project_submission_id: int,
    module_scores: Dict[int, int],  # module_id -> points
    judge_user_id: int,
    overall_feedback: Optional[str] = None
) -> Dict[str, Any]:
    """
    Score multiple modules in a project submission at once
    """
    # Get project submission
    project_submission = db.query(SubmissionForProject).filter(
        SubmissionForProject.id == project_submission_id
    ).first()
    
    if not project_submission:
        raise ValueError("Project submission not found")
    
    # Verify permissions
    project = get_project_by_id(db, project_submission.projectId)
    judge_user = get_user_by_id(db, judge_user_id)
    
    is_project_creator = project.createdByUserId == judge_user_id
    is_admin = judge_user.role == "admin"
    is_assigned_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_submission.projectId,
            ProjectJudge.judgeUserId == judge_user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True,
            ProjectJudge.canScoreModules == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise ValueError("Access denied")
    
    # Score each module
    results = []
    total_points_awarded = 0
    
    for module_id, points in module_scores.items():
        # Get module submission
        module_submission = db.query(SubmissionForModule).filter(
            and_(
                SubmissionForModule.submissionForProjectId == project_submission_id,
                SubmissionForModule.moduleId == module_id
            )
        ).first()
        
        if module_submission:
            try:
                result = score_module_submission(
                    db, module_submission.id, points, judge_user_id, 
                    f"Bulk scoring - {overall_feedback}" if overall_feedback else None
                )
                results.append(result)
                total_points_awarded += result["pointsAwarded"]
            except Exception as e:
                results.append({
                    "moduleId": module_id,
                    "error": str(e)
                })
    
    return {
        "projectSubmissionId": project_submission_id,
        "totalPointsAwarded": total_points_awarded,
        "moduleResults": results,
        "overallFeedback": overall_feedback
    }
