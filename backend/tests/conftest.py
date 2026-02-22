"""
Pytest configuration and fixtures for Q-FRAG backend tests.
"""

import pytest
import sys
import os

# Add parent directory to path to enable imports
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)


@pytest.fixture
def flask_app():
    """Create and configure a Flask app instance for testing."""
    # Import the app.py module (not the app package)
    import importlib.util
    spec = importlib.util.spec_from_file_location("app_module", os.path.join(parent_dir, "app.py"))
    app_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app_module)
    
    app_module.app.config['TESTING'] = True
    return app_module.app


@pytest.fixture
def client(flask_app):
    """Create a test client for the Flask app."""
    # Reset rate limiter before each test
    from api.rate_limiter import get_rate_limiter
    rate_limiter = get_rate_limiter()
    rate_limiter.requests.clear()
    
    with flask_app.test_client() as client:
        yield client
