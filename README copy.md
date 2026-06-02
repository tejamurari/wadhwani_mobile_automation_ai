# Python Test Automation Framework

A comprehensive, scalable Python-based test automation framework built with Selenium WebDriver, pytest, and modern Python practices.

## 🚀 Features

- **Modern Python Stack**: Built with Python 3.8+, pytest, and type hints
- **Cross-Browser Support**: Chrome, Firefox, Safari, Edge with automatic WebDriver management
- **Parallel Execution**: pytest-xdist for fast test execution
- **Rich Reporting**: Allure Reports with screenshots, videos, and trend analysis
- **Page Object Model**: Clean, maintainable page object implementation with type safety
- **Data-Driven Testing**: Support for Excel, CSV, JSON, and database test data
- **CI/CD Ready**: Docker containers, GitHub Actions, and Jenkins integration
- **Cloud Execution**: Support for Selenium Grid and cloud providers
- **Smart Waiting**: Intelligent element waiting strategies with retry mechanisms
- **Screenshot & Video**: Automatic capture on failures with annotation support

## 📋 Requirements

- Python 3.8 or higher
- pip package manager
- Google Chrome, Firefox, or other supported browsers
- (Optional) Docker for containerized execution

## 🛠 Installation

### Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd python-automation-framework

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run sample tests
pytest tests/ --html=reports/report.html --alluredir=reports/allure-results
```

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run type checking
mypy src/

# Run linting
black src/ tests/
flake8 src/ tests/
```

## 📖 Quick Usage Guide

### Basic Test Example

```python
import pytest
from src.core.base_test import BaseTest
from src.pages.login_page import LoginPage

class TestLogin(BaseTest):

    def test_successful_login(self):
        # Navigate to application
        self.navigate_to_environment_url()

        # Initialize page object
        login_page = LoginPage(self.driver)

        # Perform login
        login_page.login("user@example.com", "password")

        # Verify successful login
        assert login_page.is_login_successful()
```

### Page Object Example

```python
from typing import Tuple
from selenium.webdriver.common.by import By
from src.core.base_page import BasePage

class LoginPage(BasePage):

    # Locators
    EMAIL_INPUT: Tuple[str, str] = (By.ID, "email")
    PASSWORD_INPUT: Tuple[str, str] = (By.ID, "password")
    LOGIN_BUTTON: Tuple[str, str] = (By.XPATH, "//button[@type='submit']")
    SUCCESS_MESSAGE: Tuple[str, str] = (By.CLASS_NAME, "success-message")

    def login(self, email: str, password: str) -> None:
        """Perform user login."""
        self.send_keys(self.EMAIL_INPUT, email)
        self.send_keys(self.PASSWORD_INPUT, password)
        self.click_element(self.LOGIN_BUTTON)

    def is_login_successful(self) -> bool:
        """Check if login was successful."""
        return self.is_element_visible(self.SUCCESS_MESSAGE)
```

## ⚙️ Configuration

### Basic Configuration (`config/config.yaml`)

```yaml
browser:
  default: chrome
  headless: false
  window_size: "1920x1080"

environment:
  test_url: "https://example.com"
  staging_url: "https://staging.example.com"

selenium:
  explicit_wait: 15
  retry_count: 3
  screenshot_on_failure: true

parallel_execution:
  enabled: true
  thread_count: 4
```

### Environment Variables

```bash
# Override configuration with environment variables
export BROWSER=firefox
export HEADLESS=true
export TEST_URL=https://custom-url.com
export PARALLEL_THREADS=8
```

## 🏃‍♂️ Running Tests

### Local Execution

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_login.py

# Run with specific browser
pytest --browser=firefox

# Run in headless mode
pytest --headless

# Run in parallel
pytest -n 4

# Generate HTML report
pytest --html=reports/report.html

# Generate Allure report
pytest --alluredir=reports/allure-results
allure serve reports/allure-results
```

### Docker Execution

```bash
# Build Docker image
docker build -t python-automation-framework .

# Run tests in container
docker run --rm -v $(pwd)/reports:/app/reports python-automation-framework

# Run with Selenium Grid
docker-compose up -d
docker-compose exec test-runner pytest
```

### CI/CD Integration

#### GitHub Actions

```yaml
# .github/workflows/tests.yml
name: Test Automation

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        browser: [chrome, firefox]
        python-version: [3.8, 3.9, 3.10, 3.11]

    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install dependencies
      run: |
        pip install -r requirements.txt

    - name: Run tests
      run: |
        pytest --browser=${{ matrix.browser }} --alluredir=reports/allure-results

    - name: Generate Allure Report
      uses: simple-elf/allure-report-action@master
      if: always()
      with:
        allure_results: reports/allure-results
```

## 📊 Reporting

### Allure Reports

The framework generates rich Allure reports with:

- Test execution trends and history
- Screenshot and video attachments
- Detailed test steps and logs
- Browser and environment information
- Failure analysis and categorization

```bash
# Generate and serve Allure report
allure serve reports/allure-results
```

### HTML Reports

Simple HTML reports using pytest-html:

```bash
pytest --html=reports/report.html --self-contained-html
```

## 📁 Project Structure

```
python-automation-framework/
├── src/                           # Framework source code
│   ├── core/                      # Core framework components
│   │   ├── webdriver_manager.py   # WebDriver management
│   │   ├── config_manager.py      # Configuration handling
│   │   ├── base_page.py          # Base page object
│   │   └── base_test.py          # Base test class
│   ├── utils/                     # Utility modules
│   │   ├── screenshot_utils.py   # Screenshot utilities
│   │   └── data_utils.py         # Data handling utilities
│   └── pages/                     # Page object implementations
├── tests/                         # Test implementations
│   ├── test_data/                # Test data files
│   └── test_suites/              # Test suite organization
├── config/                        # Configuration files
│   └── config.yaml               # Main configuration
├── reports/                       # Generated reports
├── docs/                         # Documentation
├── requirements.txt              # Python dependencies
├── pytest.ini                   # pytest configuration
├── docker-compose.yml           # Container orchestration
└── README.md                    # This file
```

## 🔧 Advanced Features

### Data-Driven Testing

```python
import pandas as pd
import pytest

class TestUserRegistration(BaseTest):

    @pytest.mark.parametrize("user_data", pd.read_excel("test_data/users.xlsx").to_dict('records'))
    def test_user_registration(self, user_data):
        registration_page = RegistrationPage(self.driver)
        registration_page.register_user(user_data)
        assert registration_page.is_registration_successful()
```

### Custom Wait Conditions

```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class CustomConditions:
    @staticmethod
    def element_text_matches_pattern(locator, pattern):
        def _predicate(driver):
            element = driver.find_element(*locator)
            return re.match(pattern, element.text)
        return _predicate

# Usage
wait = WebDriverWait(self.driver, 10)
wait.until(CustomConditions.element_text_matches_pattern(locator, r'\d+ items'))
```

### Screenshot Annotations

```python
# Take annotated screenshot
annotations = [
    {"type": "text", "x": 100, "y": 50, "text": "Login Button", "color": "red"},
    {"type": "rectangle", "x1": 95, "y1": 45, "x2": 200, "y2": 75, "color": "red"}
]
ScreenshotUtils.take_annotated_screenshot(self.driver, annotations, "login_page")
```

### API Integration Testing

```python
import requests

class TestAPIIntegration(BaseTest):

    def test_ui_api_consistency(self):
        # Get data from UI
        profile_page = ProfilePage(self.driver)
        ui_data = profile_page.get_user_profile()

        # Get same data from API
        api_response = requests.get(f"{API_BASE_URL}/user/profile")
        api_data = api_response.json()

        # Compare UI and API data
        assert ui_data == api_data
```

## 🐛 Debugging

### VS Code Integration

```json
// .vscode/launch.json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Debug Tests",
            "type": "python",
            "request": "launch",
            "module": "pytest",
            "args": ["tests/test_login.py::TestLogin::test_successful_login", "-v", "-s"],
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        }
    ]
}
```

### Debugging Failed Tests

```python
# Add to test for debugging
def test_with_debugging(self):
    try:
        # Test logic here
        assert some_condition
    except AssertionError:
        # Take screenshot and gather debug info
        self.take_screenshot("debug_failure")
        print(f"Current URL: {self.driver.current_url}")
        print(f"Page source: {self.driver.page_source}")
        raise
```

## 🔒 Security Best Practices

- Store sensitive data in environment variables or secure vaults
- Use HTTPS for all external communications
- Implement proper credential rotation
- Audit and monitor test execution logs
- Use encrypted configuration files for sensitive environments

## 📈 Performance Optimization

- Use parallel execution with pytest-xdist
- Implement smart waiting strategies
- Optimize page object locators
- Use headless browsers for faster execution
- Implement test data caching
- Monitor and profile test execution times

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Run the full test suite
5. Submit a pull request

### Development Guidelines

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Write comprehensive tests
- Update documentation for new features
- Use semantic commit messages

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Documentation**: Check the `docs/` directory for detailed guides
- **Issues**: Report bugs and feature requests in the GitHub Issues
- **Wiki**: Additional examples and tutorials in the project wiki
- **Community**: Join our discussion forums for support and best practices

## 🔄 Changelog

See [CHANGELOG.md](CHANGELOG.md) for details on releases and updates.

---

**Built with ❤️ for the testing community**