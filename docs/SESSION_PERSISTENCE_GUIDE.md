# Session Persistence for Android CDP Testing

This document explains how to use the session persistence features to avoid repeated logins across test instances.

## Problem Solved

Previously, every test instance required a fresh login because:
- Each test created a new browser context/page
- No session state was maintained between tests
- Chrome data was cleared on each test start
- No login state detection was implemented

## Solution Overview

The session persistence solution includes:

1. **SessionManager**: Manages login state across tests
2. **Enhanced Base Test**: Checks existing login state
3. **Updated Page Object**: Detects login state from page content
4. **Pytest Fixtures**: Provide session-scoped login functionality

## Key Components

### 1. SessionManager (`src/core/session_manager.py`)

Manages login state persistence across tests:

```python
from src.core.session_manager import SessionManager

# Initialize session manager
SessionManager.initialize()

# Check if logged in
is_logged_in = SessionManager.is_logged_in("session_key")

# Set login state
SessionManager.set_login_state(True, "session_key")

# Check login state from page
is_logged_in = SessionManager.check_login_state_from_page(page)
```

### 2. Enhanced Base Test (`src/core/android_cdp_base_test.py`)

Automatically checks login state during setup:

```python
class MyTest(AndroidCDPBaseTest):
    def test_something(self):
        # Login state is automatically checked during setup
        # Use self.is_logged_in() to check current state
        # Use self.ensure_logged_in(callback) to ensure login
        pass
```

### 3. Updated Page Object (`src/pages/wadhwani_login_page_android_cdp.py`)

Detects login state and provides smart login methods:

```python
login_page = WadhwaniLoginPageAndroidCDP(test_instance)

# Check if already logged in
if login_page.check_login_state():
    print("Already logged in!")

# Ensure login (only if needed)
login_page.ensure_logged_in(phone_number, otp)
```

### 4. Pytest Fixtures (`src/fixtures/login_fixtures.py`)

Provide different levels of login persistence:

```python
# Session-scoped login (login once for entire test session)
def test_something(logged_in_session):
    pass

# Function-scoped login (login for individual test)
def test_something(ensure_logged_in):
    pass

# Login page instance
def test_something(login_page):
    login_page.ensure_logged_in()
```

## Usage Examples

### Example 1: Session-Scoped Login

```python
@pytest.mark.android_cdp
class TestSessionLogin(AndroidCDPBaseTest):
    
    def test_initial_login(self, logged_in_session):
        """First test - performs login for session"""
        if not logged_in_session:
            pytest.skip("Login failed")
        
        # User is now logged in for entire session
        self.login_page = WadhwaniLoginPageAndroidCDP(self)
        self.login_page.navigate_to_login_page()
        
        assert self.login_page.check_login_state()
    
    def test_reuse_login(self, logged_in_session):
        """Second test - reuses session login"""
        if not logged_in_session:
            pytest.skip("Login failed")
        
        # No new login needed - reuses from previous test
        self.login_page = WadhwaniLoginPageAndroidCDP(self)
        self.login_page.navigate_to_login_page()
        
        assert self.login_page.check_login_state()
```

### Example 2: Individual Login Fallback

```python
@pytest.mark.android_cdp
class TestIndividualLogin(AndroidCDPBaseTest):
    
    def test_with_fallback(self, ensure_logged_in):
        """Test with individual login fallback"""
        if not ensure_logged_in:
            pytest.skip("Login failed")
        
        # Login is ensured for this specific test
        self.login_page = WadhwaniLoginPageAndroidCDP(self)
        self.login_page.navigate_to_login_page()
        
        assert self.login_page.check_login_state()
```

### Example 3: Using Login Page Fixture

```python
@pytest.mark.android_cdp
class TestWithFixture(AndroidCDPBaseTest):
    
    def test_with_page_fixture(self, login_page):
        """Test using login page fixture"""
        if not login_page:
            pytest.skip("Login page not available")
        
        # Use the provided login page instance
        login_page.navigate_to_login_page()
        login_page.ensure_logged_in()
        
        assert login_page.check_login_state()
```

### Example 4: Automatic Login for Marked Tests

```python
@pytest.mark.android_cdp
@pytest.mark.requires_login
class TestAutomaticLogin(AndroidCDPBaseTest):
    
    def test_automatic_login(self):
        """Test automatically ensures login due to marker"""
        # Login is automatically ensured before test execution
        self.login_page = WadhwaniLoginPageAndroidCDP(self)
        self.login_page.navigate_to_login_page()
        
        assert self.login_page.check_login_state()
```

## Configuration

### Session State File

Login state is persisted in `session_state.json`:

```json
{
  "login_state": {
    "wadhwani_session": true,
    "default": false
  },
  "session_data": {
    "wadhwani_session": {
      "phone_number": "9036722762",
      "last_login": "2024-01-01T12:00:00Z"
    }
  },
  "last_updated": 1704110400.0
}
```

### Chrome Configuration

To enable session persistence, update your Chrome configuration:

```yaml
android_cdp:
  chrome:
    clear_data_on_start: false  # Set to false to preserve sessions
    use_existing_browser: true   # Set to true to reuse existing browser
```

## Best Practices

### 1. Use Session-Scoped Login for Related Tests

```python
# Good: Related tests share login
def test_login(logged_in_session):
    # Login once for session
    pass

def test_chatbot(logged_in_session):
    # Reuse session login
    pass

def test_logout(logged_in_session):
    # Reuse session login
    pass
```

### 2. Use Individual Login for Isolated Tests

```python
# Good: Isolated tests use individual login
def test_login_validation(ensure_logged_in):
    # Each test gets fresh login
    pass

def test_error_handling(ensure_logged_in):
    # Each test gets fresh login
    pass
```

### 3. Clear Session When Needed

```python
from src.core.session_manager import SessionManager

def test_cleanup():
    # Clear session data
    SessionManager.clear_session("wadhwani_session")
    SessionManager.clear_all_sessions()
```

### 4. Handle Login Failures Gracefully

```python
def test_with_login_check(logged_in_session):
    if not logged_in_session:
        pytest.skip("Login failed - skipping test")
    
    # Continue with test
    pass
```

## Troubleshooting

### Common Issues

1. **Login State Not Persisting**
   - Check if `clear_data_on_start` is set to `false`
   - Verify session state file is being created
   - Check browser context is being reused

2. **Tests Still Requiring Login**
   - Ensure fixtures are properly imported
   - Check test method parameters include login fixtures
   - Verify SessionManager is initialized

3. **Session State File Issues**
   - Delete `session_state.json` to reset
   - Check file permissions
   - Verify JSON format is valid

### Debug Commands

```python
# Check session state
from src.core.session_manager import SessionManager
SessionManager.initialize()
print(SessionManager.get_active_sessions())
print(SessionManager.is_logged_in("wadhwani_session"))

# Clear all sessions
SessionManager.clear_all_sessions()
```

## Migration Guide

### From Old Tests to Session-Scoped Tests

**Before:**
```python
def test_something(self):
    self.login_page = WadhwaniLoginPageAndroidCDP(self)
    self.login_page.navigate_to_login_page()
    self.login_page.perform_complete_login_with_otp(phone, otp)
    # Test logic
```

**After:**
```python
def test_something(self, logged_in_session):
    if not logged_in_session:
        pytest.skip("Login failed")
    
    self.login_page = WadhwaniLoginPageAndroidCDP(self)
    self.login_page.navigate_to_login_page()
    # Test logic (login already done)
```

## Performance Benefits

- **Reduced Test Execution Time**: Login performed once per session instead of per test
- **Improved Test Reliability**: Less chance of login failures affecting multiple tests
- **Better Resource Utilization**: Reuse browser contexts and pages
- **Faster Development**: Developers can run tests without waiting for repeated logins

## Conclusion

The session persistence solution provides a robust way to avoid repeated logins while maintaining test isolation and reliability. Choose the appropriate fixture based on your test requirements:

- Use `logged_in_session` for related tests that can share login state
- Use `ensure_logged_in` for isolated tests that need individual login
- Use `login_page` when you need direct control over login operations
- Use `@pytest.mark.requires_login` for automatic login on marked tests
