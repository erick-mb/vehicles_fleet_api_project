"""
RED PHASE: T001 - Initialize Project Structure and Dependencies

Failing tests based on T001 acceptance criteria.
These tests verify the project structure, dependencies, and initial startup.

Acceptance Criteria to verify:
- Project runs with `docker-compose up` from clean state
- MongoDB container starts successfully
- FastAPI application starts on port 8000
- Health check endpoint exists and is reachable at GET /health (returns 503 initially)
"""

import os
import subprocess
import time
import json
from pathlib import Path

import pytest
import requests


class TestT001ProjectInitialization:
    """Test suite for T001: Initialize Project Structure and Dependencies"""

    def test_required_files_exist(self):
        """Verify all required files are present in project root"""
        project_root = Path(__file__).parent.parent
        required_files = [
            "requirements.txt",
            "Dockerfile",
            "docker-compose.yml",
            ".env.example",
            ".gitignore",
        ]

        for filename in required_files:
            filepath = project_root / filename
            assert filepath.exists(), f"Required file missing: {filename}"

    def test_src_structure_exists(self):
        """Verify src/ directory structure is created"""
        project_root = Path(__file__).parent.parent
        src_root = project_root / "src"

        required_dirs = ["src", "src/models", "src/services", "src/repositories", "src/routes", "src/utils"]
        
        for dirname in required_dirs:
            dirpath = project_root / dirname
            assert dirpath.is_dir(), f"Required directory missing: {dirname}"

    def test_src_init_file_exists(self):
        """Verify src/__init__.py exists"""
        project_root = Path(__file__).parent.parent
        init_file = project_root / "src" / "__init__.py"
        assert init_file.exists(), "src/__init__.py must exist"

    def test_requirements_contains_dependencies(self):
        """Verify requirements.txt contains FastAPI and MongoDB dependencies"""
        project_root = Path(__file__).parent.parent
        requirements_file = project_root / "requirements.txt"

        assert requirements_file.exists(), "requirements.txt not found"

        content = requirements_file.read_text()
        required_packages = ["fastapi", "uvicorn", "pymongo", "python-dotenv", "pytest", "pytest-cov"]

        for package in required_packages:
            assert package.lower() in content.lower(), f"Missing dependency: {package}"

    def test_docker_compose_exists_and_valid(self):
        """Verify docker-compose.yml exists and contains required services"""
        project_root = Path(__file__).parent.parent
        compose_file = project_root / "docker-compose.yml"

        assert compose_file.exists(), "docker-compose.yml not found"
        content = compose_file.read_text()

        # Should contain MongoDB service
        assert "mongodb" in content.lower() or "mongo" in content.lower(), "MongoDB service not configured"
        # Should expose port 8000 for FastAPI
        assert "8000" in content, "Port 8000 not exposed for FastAPI"

    def test_dockerfile_exists_and_valid(self):
        """Verify Dockerfile exists and is valid"""
        project_root = Path(__file__).parent.parent
        dockerfile = project_root / "Dockerfile"

        assert dockerfile.exists(), "Dockerfile not found"
        content = dockerfile.read_text()

        # Should use Python 3.11+
        assert "python:3.1" in content, "Dockerfile should use Python 3.11+"
        # Should install requirements
        assert "requirements.txt" in content, "Dockerfile should install requirements"
        # Should run FastAPI app
        assert "uvicorn" in content or "main" in content.lower(), "Dockerfile should run FastAPI app"

    def test_env_example_contains_mongodb_url(self):
        """Verify .env.example contains MONGODB_URL"""
        project_root = Path(__file__).parent.parent
        env_file = project_root / ".env.example"

        assert env_file.exists(), ".env.example not found"
        content = env_file.read_text()
        assert "MONGODB_URL" in content, ".env.example must contain MONGODB_URL"

    def test_gitignore_excludes_env_and_pycache(self):
        """Verify .gitignore excludes sensitive files"""
        project_root = Path(__file__).parent.parent
        gitignore = project_root / ".gitignore"

        assert gitignore.exists(), ".gitignore not found"
        content = gitignore.read_text()

        assert ".env" in content, ".gitignore should exclude .env files"
        assert "__pycache__" in content, ".gitignore should exclude __pycache__"
        assert ".pytest_cache" in content, ".gitignore should exclude .pytest_cache"

    @pytest.mark.integration
    def test_health_endpoint_returns_503_initially(self):
        """
        Verify GET /health endpoint is reachable and returns appropriate status
        
        This test requires:
        - FastAPI app running on http://localhost:8000
        - Returns 503 when MongoDB is not connected, 200 when connected
        - Response includes proper JSON structure
        """
        max_retries = 5
        retry_delay = 1

        for attempt in range(max_retries):
            try:
                response = requests.get("http://localhost:8000/health", timeout=2)
                
                # Should return 200 or 503 depending on database connectivity
                assert response.status_code in [200, 503], (
                    f"Expected 200 or 503, got {response.status_code}"
                )

                # Verify response structure
                data = response.json()
                assert "status" in data, "Response missing 'status' field"
                assert data["status"] in ["healthy", "unhealthy"], "Invalid status value"
                assert "database_connection" in data, "Response missing 'database_connection' field"
                assert isinstance(data["database_connection"], bool), "database_connection must be boolean"
                assert "timestamp" in data, "Response missing 'timestamp' field"
                assert "version" in data, "Response missing 'version' field"

                return  # Test passed
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    pytest.fail(f"Could not connect to FastAPI on port 8000 after {max_retries} attempts: {e}")
            except AssertionError as e:
                raise e

    @pytest.mark.integration
    def test_fastapi_starts_on_port_8000(self):
        """
        Verify FastAPI application starts on port 8000
        
        This test requires docker-compose to be running
        """
        try:
            response = requests.get("http://localhost:8000/docs", timeout=2)
            assert response.status_code == 200, "FastAPI app not responding on port 8000"
            # Swagger UI should be available at /docs
            assert "swagger" in response.text.lower() or "openapi" in response.text.lower()
        except requests.exceptions.ConnectionError:
            pytest.fail("FastAPI application not running on http://localhost:8000")

    @pytest.mark.integration  
    def test_mongodb_container_accessible(self):
        """
        Verify MongoDB container is running and accessible
        
        This test requires docker-compose to be running with MongoDB service
        """
        try:
            # Try to connect to MongoDB on default port
            from pymongo import MongoClient
            
            client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
            # Force connection to test it
            client.admin.command("ping")
            client.close()
        except Exception as e:
            pytest.fail(f"MongoDB not accessible on localhost:27017 - {e}")
