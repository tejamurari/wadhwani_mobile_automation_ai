"""
Pytest fixtures for session-scoped login functionality.

This module provides fixtures that enable session persistence across tests,
avoiding repeated logins when the user is already authenticated.
"""

import pytest
from loguru import logger

from src.core.session_manager import SessionManager
from src.pages.wadhwani_login_page_android_cdp import WadhwaniLoginPageAndroidCDP


@pytest.fixture(scope="session")
def session_login_manager():
    """
    Session-scoped fixture to manage login state across all tests.
    
    This fixture ensures that login is performed only once per test session
    and maintains the login state across all tests.
    """
    logger.info("Initializing session login manager")
    SessionManager.initialize()
    
    yield SessionManager
    
    # Cleanup at end of session
    logger.info("Cleaning up session login manager")
    SessionManager.cleanup()


@pytest.fixture(scope="session")
def logged_in_session(request):
    """
    Session-scoped fixture that ensures user is logged in for the entire test session.
    
    This fixture will:
    1. Check if user is already logged in
    2. Perform login if needed
    3. Maintain login state across all tests in the session
    
    Usage:
        def test_something(logged_in_session):
            # User is guaranteed to be logged in
            pass
    """
    # Initialize SessionManager first
    SessionManager.initialize()
    
    session_key = "wadhwani_session"
    
    # Check if already logged in
    if SessionManager.is_logged_in(session_key):
        logger.info("✅ User already logged in for session")
        yield True
        return
    
    logger.info("❌ User not logged in - performing session login")
    
    # Get the test instance from request
    test_instance = None
    if hasattr(request, 'instance') and request.instance:
        test_instance = request.instance
    else:
        # Try to get from request node
        if hasattr(request, 'node') and hasattr(request.node, 'instance'):
            test_instance = request.node.instance
    
    if not test_instance:
        logger.warning("No test instance available for session login")
        yield False
        return
    
    # Initialize login page
    login_page = WadhwaniLoginPageAndroidCDP(test_instance)
    
    # Navigate to login page
    try:
        login_page.navigate_to_login_page()
        
        # Perform login
        phone_number = "9036722762"
        otp = "1234"
        
        success = login_page.ensure_logged_in(phone_number, otp)
        
        if success:
            logger.info("✅ Session login completed successfully")
            SessionManager.set_login_state(True, session_key)
            
            # Save storage state for future sessions
            if hasattr(test_instance, 'context') and test_instance.context:
                SessionManager.save_storage_state(test_instance.context, session_key)
                logger.info("✅ Storage state saved for session persistence")
            
            yield True
        else:
            logger.error("❌ Session login failed")
            yield False
            
    except Exception as e:
        logger.error(f"Session login failed: {str(e)}")
        yield False


@pytest.fixture(scope="function")
def ensure_logged_in(request):
    """
    Function-scoped fixture that ensures user is logged in for individual tests.
    
    This fixture will:
    1. Check session login state first
    2. Perform login if needed for this specific test
    3. Work with both session-scoped and function-scoped tests
    
    Usage:
        def test_something(ensure_logged_in):
            # User is guaranteed to be logged in
            pass
    """
    # Initialize SessionManager first
    SessionManager.initialize()
    
    session_key = "wadhwani_session"
    
    # Check session login state first
    if SessionManager.is_logged_in(session_key):
        logger.info("✅ User logged in from session - skipping individual login")
        yield True
        return
    
    logger.info("❌ User not logged in - performing individual login")
    
    # Get the test instance
    test_instance = None
    if hasattr(request, 'instance') and request.instance:
        test_instance = request.instance
    elif hasattr(request, 'node') and hasattr(request.node, 'instance'):
        test_instance = request.node.instance
    
    if not test_instance:
        logger.warning("No test instance available for individual login")
        yield False
        return
    
    # Initialize login page
    login_page = WadhwaniLoginPageAndroidCDP(test_instance)
    
    try:
        # Navigate to login page
        login_page.navigate_to_login_page()
        
        # Perform login
        phone_number = "9036722762"
        otp = "1234"
        
        success = login_page.ensure_logged_in(phone_number, otp)
        
        if success:
            logger.info("✅ Individual login completed successfully")
            SessionManager.set_login_state(True, session_key)
            yield True
        else:
            logger.error("❌ Individual login failed")
            yield False
            
    except Exception as e:
        logger.error(f"Individual login failed: {str(e)}")
        yield False


@pytest.fixture(scope="function")
def login_page(request):
    """
    Function-scoped fixture that provides a login page instance.
    
    This fixture will:
    1. Create a login page instance
    2. Check login state
    3. Provide the page object for test use
    
    Usage:
        def test_something(login_page):
            # Use login_page for login operations
            login_page.ensure_logged_in()
    """
    # Initialize SessionManager first
    SessionManager.initialize()
    
    # Get the test instance
    test_instance = None
    if hasattr(request, 'instance') and request.instance:
        test_instance = request.instance
    elif hasattr(request, 'node') and hasattr(request.node, 'instance'):
        test_instance = request.node.instance
    
    if not test_instance:
        logger.warning("No test instance available for login page")
        yield None
        return
    
    # Initialize login page
    login_page_instance = WadhwaniLoginPageAndroidCDP(test_instance)
    
    yield login_page_instance


@pytest.fixture(scope="session")
def session_login_page(request):
    """
    Session-scoped fixture that provides a login page instance for the entire session.
    
    This fixture will:
    1. Create a login page instance
    2. Perform login once for the session
    3. Provide the page object for all tests
    
    Usage:
        def test_something(session_login_page):
            # Use session_login_page for login operations
            # Login is already done at session level
    """
    # Initialize SessionManager first
    SessionManager.initialize()
    
    # Get the test instance from the first test
    test_instance = None
    if hasattr(request, 'instance') and request.instance:
        test_instance = request.instance
    elif hasattr(request, 'node') and hasattr(request.node, 'instance'):
        test_instance = request.node.instance
    
    if not test_instance:
        logger.warning("No test instance available for session login page")
        yield None
        return
    
    # Initialize login page
    login_page_instance = WadhwaniLoginPageAndroidCDP(test_instance)
    
    # Perform login if not already done
    session_key = "wadhwani_session"
    if not SessionManager.is_logged_in(session_key):
        try:
            login_page_instance.navigate_to_login_page()
            success = login_page_instance.ensure_logged_in()
            if success:
                SessionManager.set_login_state(True, session_key)
                logger.info("✅ Session login completed via session_login_page fixture")
            else:
                logger.error("❌ Session login failed via session_login_page fixture")
        except Exception as e:
            logger.error(f"Session login failed via session_login_page fixture: {str(e)}")
    
    yield login_page_instance


# Pytest markers for login-related tests
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "requires_login: mark test as requiring user login"
    )
    config.addinivalue_line(
        "markers", "session_login: mark test as using session-scoped login"
    )


# Hook to automatically ensure login for tests marked with @pytest.mark.requires_login
@pytest.fixture(autouse=True)
def auto_login_for_marked_tests(request):
    """
    Automatically ensure login for tests marked with @pytest.mark.requires_login.
    
    This fixture runs automatically and checks if the test is marked with
    @pytest.mark.requires_login, then ensures the user is logged in.
    """
    # Check if test is marked with requires_login
    if request.node.get_closest_marker('requires_login'):
        logger.info(f"Test {request.node.name} marked as requiring login")
        
        # Get the test instance
        test_instance = None
        if hasattr(request, 'instance') and request.instance:
            test_instance = request.instance
        elif hasattr(request, 'node') and hasattr(request.node, 'instance'):
            test_instance = request.node.instance
        
        if test_instance:
            # Use the ensure_logged_in method from the base test
            if hasattr(test_instance, 'ensure_logged_in'):
                test_instance.ensure_logged_in(
                    lambda: test_instance.login_page.ensure_logged_in() if hasattr(test_instance, 'login_page') else None
                )
            else:
                logger.warning("Test instance does not have ensure_logged_in method")
