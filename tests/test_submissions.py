import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.database import get_db
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
from app.modules.submissions.submissionForProject.models import SubmissionForProject
from app.modules.submissions.submissionForModule.models import SubmissionForModule
from app.modules.submissions.submissionForSubmittal.models import SubmissionForSubmittal
from app.modules.users.models import User

class TestSubmissions:
    """Test suite for submission workflows"""

    @pytest.fixture
    async def test_user(self, db_session: AsyncSession):
        """Create a test user"""
        user = User(
            name="Test User",
            email="test@example.com",
            username="testuser",
            password="hashedpassword",
            role="user"
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        return user

    @pytest.fixture
    async def test_project_creator(self, db_session: AsyncSession):
        """Create a test project creator"""
        creator = User(
            name="Project Creator",
            email="creator@example.com",
            username="creator",
            password="hashedpassword",
            role="user"
        )
        db_session.add(creator)
        await db_session.commit()
        await db_session.refresh(creator)
        return creator

    @pytest.fixture
    async def test_project(self, db_session: AsyncSession, test_project_creator):
        """Create a test project"""
        project = Project(
            title="Test Project",
            description="A test project for submissions",
            category="Web Development",
            privacy="public",
            difficultyLevel="beginner",
            points=100,
            createdByUserId=test_project_creator.id
        )
        db_session.add(project)
        await db_session.commit()
        await db_session.refresh(project)
        return project

    @pytest.fixture
    async def test_module(self, db_session: AsyncSession, test_project):
        """Create a test module"""
        module = Module(
            title="Test Module",
            description="A test module for submissions",
            moduleNumber=1,
            points=50,
            category="standard",
            projectId=test_project.id,
            createdByUserId=test_project.createdByUserId
        )
        db_session.add(module)
        await db_session.commit()
        await db_session.refresh(module)
        return module

    @pytest.fixture
    async def test_submittal(self, db_session: AsyncSession, test_module):
        """Create a test submittal"""
        submittal = Submittal(
            title="Test Submittal",
            type="text",
            requirement_no=1,
            moduleId=test_module.id
        )
        db_session.add(submittal)
        await db_session.commit()
        await db_session.refresh(submittal)
        return submittal

    @pytest.fixture
    async def authenticated_client(self, test_user):
        """Create an authenticated HTTP client"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Mock authentication by setting headers
            client.headers.update({
                "Authorization": f"Bearer mock_token_{test_user.id}",
                "X-User-ID": str(test_user.id)
            })
            yield client

    async def test_start_project_success(self, authenticated_client, test_project, test_user):
        """Test successfully starting a project"""
        response = await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] is True
        assert data["data"]["project"] == test_project.id
        assert data["data"]["user"] == test_user.id
        assert data["data"]["status"] == "started"

    async def test_start_project_already_started(self, authenticated_client, test_project, test_user, db_session):
        """Test starting a project that's already started"""
        # First, start the project
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        # Try to start again
        response = await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "already started" in data["error"]["message"].lower()

    async def test_start_own_project_forbidden(self, test_project_creator, test_project):
        """Test that project creators cannot start their own projects"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{test_project_creator.id}",
                "X-User-ID": str(test_project_creator.id)
            })
            
            response = await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": test_project.id}
            )
            
            assert response.status_code == 400
            data = response.json()
            assert "cannot start your own project" in data["error"]["message"].lower()

    async def test_start_module_success(self, authenticated_client, test_project, test_module, test_user, db_session):
        """Test successfully starting a module"""
        # First start the project
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        # Then start the module
        response = await authenticated_client.post(
            "/api/v1/submissions/modules/start_module",
            json={"module_id": test_module.id, "project_id": test_project.id}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] is True
        assert data["data"]["module"] == test_module.id
        assert data["data"]["project"] == test_project.id
        assert data["data"]["user"] == test_user.id
        assert data["data"]["status"] == "started"

    async def test_start_module_without_project(self, authenticated_client, test_module, test_project):
        """Test starting a module without starting the project first"""
        response = await authenticated_client.post(
            "/api/v1/submissions/modules/start_module",
            json={"module_id": test_module.id, "project_id": test_project.id}
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "must start the project" in data["error"]["message"].lower()

    async def test_create_submittal_submission_success(self, authenticated_client, test_project, test_module, test_submittal, test_user):
        """Test successfully creating a submittal submission"""
        # Start project and module first
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        await authenticated_client.post(
            "/api/v1/submissions/modules/start_module",
            json={"module_id": test_module.id, "project_id": test_project.id}
        )
        
        # Create submittal submission
        form_data = {
            "payload": '{"submittal_id": ' + str(test_submittal.id) + ', "module_id": ' + str(test_module.id) + ', "project_id": ' + str(test_project.id) + ', "submission_text": "This is my test submission"}'
        }
        
        response = await authenticated_client.post(
            "/api/v1/submissions/submittals/create_submission",
            data=form_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] is True
        assert data["data"]["submittal"] == test_submittal.id
        assert data["data"]["submissionText"] == "This is my test submission"

    async def test_create_submittal_submission_without_module(self, authenticated_client, test_project, test_module, test_submittal):
        """Test creating submittal submission without starting module"""
        # Start project only
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        # Try to create submittal submission
        form_data = {
            "payload": '{"submittal_id": ' + str(test_submittal.id) + ', "module_id": ' + str(test_module.id) + ', "project_id": ' + str(test_project.id) + ', "submission_text": "This is my test submission"}'
        }
        
        response = await authenticated_client.post(
            "/api/v1/submissions/submittals/create_submission",
            data=form_data
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "must start the module" in data["error"]["message"].lower()

    async def test_get_project_submissions(self, authenticated_client, test_project, test_user):
        """Test getting user's project submissions"""
        # Start a project
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        # Get submissions
        response = await authenticated_client.get(
            "/api/v1/submissions/projects/get_my_project_submissions"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] is True
        assert len(data["data"]) == 1
        assert data["data"][0]["project"] == test_project.id

    async def test_get_module_submissions(self, authenticated_client, test_project, test_module, test_user):
        """Test getting user's module submissions"""
        # Start project and module
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        await authenticated_client.post(
            "/api/v1/submissions/modules/start_module",
            json={"module_id": test_module.id, "project_id": test_project.id}
        )
        
        # Get submissions
        response = await authenticated_client.get(
            f"/api/v1/submissions/modules/get_my_module_submissions?project_id={test_project.id}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_success"] is True
        assert len(data["data"]) == 1
        assert data["data"][0]["module"] == test_module.id

    async def test_submission_workflow_integration(self, authenticated_client, test_project, test_module, test_submittal, test_user):
        """Test complete submission workflow from start to finish"""
        # 1. Start project
        project_response = await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        assert project_response.status_code == 200
        
        # 2. Start module
        module_response = await authenticated_client.post(
            "/api/v1/submissions/modules/start_module",
            json={"module_id": test_module.id, "project_id": test_project.id}
        )
        assert module_response.status_code == 200
        
        # 3. Submit work
        form_data = {
            "payload": '{"submittal_id": ' + str(test_submittal.id) + ', "module_id": ' + str(test_module.id) + ', "project_id": ' + str(test_project.id) + ', "submission_text": "Complete workflow test"}'
        }
        
        submittal_response = await authenticated_client.post(
            "/api/v1/submissions/submittals/create_submission",
            data=form_data
        )
        assert submittal_response.status_code == 200
        
        # 4. Verify all submissions exist
        project_subs = await authenticated_client.get(
            "/api/v1/submissions/projects/get_my_project_submissions"
        )
        module_subs = await authenticated_client.get(
            f"/api/v1/submissions/modules/get_my_module_submissions?project_id={test_project.id}"
        )
        submittal_subs = await authenticated_client.get(
            f"/api/v1/submissions/submittals/get_my_submissions?module_id={test_module.id}"
        )
        
        assert project_subs.status_code == 200
        assert module_subs.status_code == 200
        assert submittal_subs.status_code == 200
        
        assert len(project_subs.json()["data"]) == 1
        assert len(module_subs.json()["data"]) == 1
        assert len(submittal_subs.json()["data"]) == 1

    async def test_project_listing_with_submission_status(self, authenticated_client, test_project, test_user):
        """Test that project listing shows correct submission status"""
        # Get projects before starting
        response = await authenticated_client.get(
            "/api/v1/projects/get_projects"
        )
        assert response.status_code == 200
        projects_before = response.json()["data"]["projects"]
        
        # Find our test project
        test_proj = next((p for p in projects_before if p["id"] == test_project.id), None)
        assert test_proj is not None
        assert test_proj["isStarted"] is False
        assert test_proj["canStart"] is True
        
        # Start the project
        await authenticated_client.post(
            "/api/v1/submissions/projects/start_project",
            json={"project_id": test_project.id}
        )
        
        # Get projects after starting
        response = await authenticated_client.get(
            "/api/v1/projects/get_projects"
        )
        assert response.status_code == 200
        projects_after = response.json()["data"]["projects"]
        
        # Find our test project again
        test_proj_after = next((p for p in projects_after if p["id"] == test_project.id), None)
        assert test_proj_after is not None
        assert test_proj_after["isStarted"] is True
