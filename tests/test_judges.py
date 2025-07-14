import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.modules.users.models import User
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.judges.models import ProjectJudge
import json

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_judges.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Create test database
Base.metadata.create_all(bind=engine)

client = TestClient(app)

class TestJudgeSystem:
    """Comprehensive test suite for the judge system"""
    
    @pytest.fixture(autouse=True)
    def setup_test_data(self):
        """Set up test data before each test"""
        db = TestingSessionLocal()
        
        # Clean up existing data
        db.query(ProjectJudge).delete()
        db.query(Project).delete()
        db.query(User).delete()
        
        # Create test users
        self.creator_user = User(
            id=1,
            name="Project Creator",
            userName="creator",
            email="creator@test.com",
            role="user"
        )
        
        self.judge_user = User(
            id=2,
            name="Judge User",
            userName="judge",
            email="judge@test.com",
            role="user"
        )
        
        self.admin_user = User(
            id=3,
            name="Admin User",
            userName="admin",
            email="admin@test.com",
            role="admin"
        )
        
        # Create test project
        self.test_project = Project(
            id=1,
            title="Test Project",
            description="A test project for judge assignment",
            createdByUserId=1
        )
        
        db.add_all([self.creator_user, self.judge_user, self.admin_user, self.test_project])
        db.commit()
        db.close()
        
        # Mock authentication tokens
        self.creator_token = "creator_token"
        self.judge_token = "judge_token"
        self.admin_token = "admin_token"
    
    def test_assign_judge_success(self):
        """Test successful judge assignment"""
        # Mock authentication for creator
        with client:
            response = client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True,
                    "invitationMessage": "Welcome to the project!"
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        assert response.status_code == 201
        data = response.json()
        assert data["is_success"] == True
        assert data["data"]["projectId"] == 1
        assert data["data"]["judgeUserId"] == 2
        assert data["data"]["invitationAccepted"] == False
    
    def test_assign_judge_unauthorized(self):
        """Test judge assignment by unauthorized user"""
        with client:
            response = client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.judge_token}"}
            )
        
        assert response.status_code == 400
        assert "Only project creators and admins can assign judges" in response.json()["detail"]
    
    def test_assign_duplicate_judge(self):
        """Test assigning the same judge twice"""
        # First assignment
        with client:
            client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        # Second assignment (should fail)
        with client:
            response = client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        assert response.status_code == 400
        assert "Judge is already assigned to this project" in response.json()["detail"]
    
    def test_get_project_judges(self):
        """Test retrieving judges for a project"""
        # First assign a judge
        with client:
            client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        # Get judges
        with client:
            response = client.get(
                "/api/v1/projects/judges/1",
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert len(data["data"]) == 1
        assert data["data"][0]["judgeUserId"] == 2
    
    def test_accept_invitation(self):
        """Test judge accepting invitation"""
        # First assign a judge
        with client:
            client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        # Accept invitation
        with client:
            response = client.post(
                "/api/v1/projects/judges/invitation/accept",
                json={
                    "projectId": 1,
                    "accept": True
                },
                headers={"Authorization": f"Bearer {self.judge_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert data["data"]["invitationAccepted"] == True
    
    def test_decline_invitation(self):
        """Test judge declining invitation"""
        # First assign a judge
        with client:
            client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        # Decline invitation
        with client:
            response = client.post(
                "/api/v1/projects/judges/invitation/accept",
                json={
                    "projectId": 1,
                    "accept": False
                },
                headers={"Authorization": f"Bearer {self.judge_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert data["data"]["invitationAccepted"] == False
        assert data["data"]["isActive"] == False
    
    def test_update_judge_permissions(self):
        """Test updating judge permissions"""
        # First assign a judge
        with client:
            assign_response = client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        judge_id = assign_response.json()["data"]["id"]
        
        # Update permissions
        with client:
            response = client.put(
                f"/api/v1/projects/judges/{judge_id}",
                json={
                    "canScoreModules": False,
                    "canViewAllSubmissions": False
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert data["data"]["canScoreModules"] == False
        assert data["data"]["canViewAllSubmissions"] == False
    
    def test_remove_judge(self):
        """Test removing a judge from project"""
        # First assign a judge
        with client:
            assign_response = client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        judge_id = assign_response.json()["data"]["id"]
        
        # Remove judge
        with client:
            response = client.delete(
                f"/api/v1/projects/judges/{judge_id}",
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert data["data"] == True
    
    def test_get_judge_panel_projects(self):
        """Test getting projects for judge panel"""
        # First assign a judge
        with client:
            client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True,
                    "invitationMessage": "Welcome!"
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        # Get judge panel projects
        with client:
            response = client.get(
                "/api/v1/projects/judges/panel/projects",
                headers={"Authorization": f"Bearer {self.judge_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert len(data["data"]) == 1
        assert data["data"][0]["projectTitle"] == "Test Project"
    
    def test_get_judge_invitation_summary(self):
        """Test getting judge invitation summary"""
        # First assign a judge
        with client:
            client.post(
                "/api/v1/projects/judges/assign",
                json={
                    "projectId": 1,
                    "judgeUserId": 2,
                    "canScoreModules": True,
                    "canViewAllSubmissions": True
                },
                headers={"Authorization": f"Bearer {self.creator_token}"}
            )
        
        # Get invitation summary
        with client:
            response = client.get(
                "/api/v1/projects/judges/panel/summary",
                headers={"Authorization": f"Bearer {self.judge_token}"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] == True
        assert data["data"]["totalInvitations"] == 1
        assert data["data"]["pendingInvitations"] == 1
        assert data["data"]["acceptedInvitations"] == 0

if __name__ == "__main__":
    pytest.main([__file__])
