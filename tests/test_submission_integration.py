import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.database import get_db
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
from app.modules.users.models import User

class TestSubmissionIntegration:
    """Integration tests for complete submission workflows"""

    @pytest.fixture
    async def setup_complete_project(self, db_session: AsyncSession):
        """Set up a complete project with modules and submittals"""
        # Create users
        creator = User(
            name="Project Creator",
            email="creator@test.com",
            username="creator",
            password="hashed",
            role="user"
        )
        participant = User(
            name="Participant",
            email="participant@test.com",
            username="participant",
            password="hashed",
            role="user"
        )
        db_session.add_all([creator, participant])
        await db_session.commit()
        await db_session.refresh(creator)
        await db_session.refresh(participant)

        # Create project
        project = Project(
            title="Complete Test Project",
            description="A comprehensive test project",
            category="Web Development",
            privacy="public",
            difficultyLevel="intermediate",
            points=200,
            createdByUserId=creator.id
        )
        db_session.add(project)
        await db_session.commit()
        await db_session.refresh(project)

        # Create modules
        module1 = Module(
            title="Introduction Module",
            description="Getting started",
            moduleNumber=1,
            points=50,
            category="standard",
            projectId=project.id,
            createdByUserId=creator.id
        )
        module2 = Module(
            title="Advanced Module",
            description="Advanced concepts",
            moduleNumber=2,
            points=100,
            category="quiz",
            projectId=project.id,
            createdByUserId=creator.id
        )
        db_session.add_all([module1, module2])
        await db_session.commit()
        await db_session.refresh(module1)
        await db_session.refresh(module2)

        # Create submittals
        submittal1 = Submittal(
            title="Text Submission",
            type="text",
            requirement_no=1,
            moduleId=module1.id
        )
        submittal2 = Submittal(
            title="Link Submission",
            type="link",
            requirement_no=2,
            moduleId=module1.id
        )
        submittal3 = Submittal(
            title="File Submission",
            type="file",
            requirement_no=1,
            moduleId=module2.id
        )
        db_session.add_all([submittal1, submittal2, submittal3])
        await db_session.commit()
        await db_session.refresh(submittal1)
        await db_session.refresh(submittal2)
        await db_session.refresh(submittal3)

        return {
            "creator": creator,
            "participant": participant,
            "project": project,
            "modules": [module1, module2],
            "submittals": [submittal1, submittal2, submittal3]
        }

    async def test_complete_submission_workflow(self, setup_complete_project):
        """Test the complete submission workflow from discovery to completion"""
        data = setup_complete_project
        participant = data["participant"]
        project = data["project"]
        modules = data["modules"]
        submittals = data["submittals"]

        async with AsyncClient(app=app, base_url="http://test") as client:
            # Mock authentication
            client.headers.update({
                "Authorization": f"Bearer mock_token_{participant.id}",
                "X-User-ID": str(participant.id)
            })

            # 1. Discover projects
            response = await client.get("/api/v1/projects/get_projects")
            assert response.status_code == 200
            projects_data = response.json()
            assert projects_data["is_success"] is True
            
            # Find our project
            found_project = None
            for proj in projects_data["data"]["projects"]:
                if proj["id"] == project.id:
                    found_project = proj
                    break
            
            assert found_project is not None
            assert found_project["canStart"] is True
            assert found_project["isStarted"] is False

            # 2. Start the project
            response = await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": project.id}
            )
            assert response.status_code == 200
            project_submission = response.json()
            assert project_submission["is_success"] is True

            # 3. Verify project is now started in listing
            response = await client.get("/api/v1/projects/get_projects")
            projects_data = response.json()
            found_project = next(p for p in projects_data["data"]["projects"] if p["id"] == project.id)
            assert found_project["isStarted"] is True

            # 4. Start first module
            response = await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": modules[0].id, "project_id": project.id}
            )
            assert response.status_code == 200
            module1_submission = response.json()
            assert module1_submission["is_success"] is True

            # 5. Submit text submittal
            form_data = {
                "payload": f'{{"submittal_id": {submittals[0].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_text": "This is my text submission for the introduction module."}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            assert response.status_code == 200
            text_submission = response.json()
            assert text_submission["is_success"] is True

            # 6. Submit link submittal
            form_data = {
                "payload": f'{{"submittal_id": {submittals[1].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_link": "https://github.com/user/project"}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            assert response.status_code == 200
            link_submission = response.json()
            assert link_submission["is_success"] is True

            # 7. Start second module
            response = await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": modules[1].id, "project_id": project.id}
            )
            assert response.status_code == 200

            # 8. Verify all submissions exist
            # Check project submissions
            response = await client.get("/api/v1/submissions/projects/get_my_project_submissions")
            assert response.status_code == 200
            project_subs = response.json()["data"]
            assert len(project_subs) == 1
            assert project_subs[0]["project"] == project.id

            # Check module submissions
            response = await client.get(f"/api/v1/submissions/modules/get_my_module_submissions?project_id={project.id}")
            assert response.status_code == 200
            module_subs = response.json()["data"]
            assert len(module_subs) == 2  # Both modules started

            # Check submittal submissions
            response = await client.get(f"/api/v1/submissions/submittals/get_my_submissions?module_id={modules[0].id}")
            assert response.status_code == 200
            submittal_subs = response.json()["data"]
            assert len(submittal_subs) == 2  # Both submittals in module 1

            # 9. Verify submission content
            text_sub = next(s for s in submittal_subs if s["submittal"] == submittals[0].id)
            link_sub = next(s for s in submittal_subs if s["submittal"] == submittals[1].id)
            
            assert text_sub["submissionText"] == "This is my text submission for the introduction module."
            assert link_sub["submissionLink"] == "https://github.com/user/project"

    async def test_permission_enforcement(self, setup_complete_project):
        """Test that permissions are properly enforced throughout the workflow"""
        data = setup_complete_project
        creator = data["creator"]
        participant = data["participant"]
        project = data["project"]
        modules = data["modules"]

        # Test creator cannot start their own project
        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{creator.id}",
                "X-User-ID": str(creator.id)
            })

            response = await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": project.id}
            )
            assert response.status_code == 400
            assert "cannot start your own project" in response.json()["error"]["message"].lower()

        # Test participant cannot start module without starting project
        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{participant.id}",
                "X-User-ID": str(participant.id)
            })

            response = await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": modules[0].id, "project_id": project.id}
            )
            assert response.status_code == 400
            assert "must start the project" in response.json()["error"]["message"].lower()

    async def test_duplicate_submission_prevention(self, setup_complete_project):
        """Test that duplicate submissions are prevented"""
        data = setup_complete_project
        participant = data["participant"]
        project = data["project"]
        modules = data["modules"]
        submittals = data["submittals"]

        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{participant.id}",
                "X-User-ID": str(participant.id)
            })

            # Start project and module
            await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": project.id}
            )
            await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": modules[0].id, "project_id": project.id}
            )

            # Submit once
            form_data = {
                "payload": f'{{"submittal_id": {submittals[0].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_text": "First submission"}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            assert response.status_code == 200

            # Try to submit again
            form_data = {
                "payload": f'{{"submittal_id": {submittals[0].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_text": "Second submission"}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            assert response.status_code == 400
            assert "already submitted" in response.json()["error"]["message"].lower()

    async def test_submission_type_validation(self, setup_complete_project):
        """Test that submission types are properly validated"""
        data = setup_complete_project
        participant = data["participant"]
        project = data["project"]
        modules = data["modules"]
        submittals = data["submittals"]

        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{participant.id}",
                "X-User-ID": str(participant.id)
            })

            # Start project and module
            await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": project.id}
            )
            await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": modules[0].id, "project_id": project.id}
            )

            # Try to submit wrong type for text submittal
            form_data = {
                "payload": f'{{"submittal_id": {submittals[0].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_link": "https://example.com"}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            assert response.status_code == 400
            assert "text submission is required" in response.json()["error"]["message"].lower()

            # Try to submit wrong type for link submittal
            form_data = {
                "payload": f'{{"submittal_id": {submittals[1].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_text": "Some text"}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            assert response.status_code == 400
            assert "link submission is required" in response.json()["error"]["message"].lower()

    async def test_cross_project_module_validation(self, setup_complete_project, db_session):
        """Test that modules from different projects cannot be mixed"""
        data = setup_complete_project
        participant = data["participant"]
        project = data["project"]

        # Create another project
        other_project = Project(
            title="Other Project",
            description="Another project",
            category="Data Science",
            privacy="public",
            difficultyLevel="beginner",
            points=50,
            createdByUserId=data["creator"].id
        )
        db_session.add(other_project)
        await db_session.commit()
        await db_session.refresh(other_project)

        # Create module in other project
        other_module = Module(
            title="Other Module",
            description="Module in other project",
            moduleNumber=1,
            points=25,
            category="standard",
            projectId=other_project.id,
            createdByUserId=data["creator"].id
        )
        db_session.add(other_module)
        await db_session.commit()
        await db_session.refresh(other_module)

        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{participant.id}",
                "X-User-ID": str(participant.id)
            })

            # Start first project
            await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": project.id}
            )

            # Try to start module from different project
            response = await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": other_module.id, "project_id": project.id}
            )
            assert response.status_code == 404
            assert "module not found" in response.json()["error"]["message"].lower()

    async def test_submission_status_progression(self, setup_complete_project):
        """Test that submission statuses progress correctly"""
        data = setup_complete_project
        participant = data["participant"]
        project = data["project"]
        modules = data["modules"]
        submittals = data["submittals"]

        async with AsyncClient(app=app, base_url="http://test") as client:
            client.headers.update({
                "Authorization": f"Bearer mock_token_{participant.id}",
                "X-User-ID": str(participant.id)
            })

            # Start project - should be "started"
            response = await client.post(
                "/api/v1/submissions/projects/start_project",
                json={"project_id": project.id}
            )
            project_sub = response.json()["data"]
            assert project_sub["status"] == "started"

            # Start module - should be "started"
            response = await client.post(
                "/api/v1/submissions/modules/start_module",
                json={"module_id": modules[0].id, "project_id": project.id}
            )
            module_sub = response.json()["data"]
            assert module_sub["status"] == "started"

            # Submit work - should be "submitted"
            form_data = {
                "payload": f'{{"submittal_id": {submittals[0].id}, "module_id": {modules[0].id}, "project_id": {project.id}, "submission_text": "My submission"}}'
            }
            response = await client.post(
                "/api/v1/submissions/submittals/create_submission",
                data=form_data
            )
            submittal_sub = response.json()["data"]
            assert submittal_sub["status"] == "submitted"
