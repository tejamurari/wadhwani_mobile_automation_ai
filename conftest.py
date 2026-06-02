"""
Pytest configuration and hooks for the test automation framework.

This module provides pytest hooks for screenshot attachment,
test reporting, and other framework-specific configurations.
"""

import os
import pytest
from pathlib import Path
from loguru import logger
from src.core.config_manager import ConfigManager
from src.utils.screenshot_utils import ScreenshotUtils
from src.utils.allure_utils import AllureStepHelper, attach_test_environment_info

# Import login fixtures to make them available globally
from src.fixtures.login_fixtures import (
    session_login_manager,
    logged_in_session,
    ensure_logged_in,
    login_page,
    session_login_page
)

# Global storage for screenshot paths - now stores lists of screenshots per test
_screenshot_paths = {}


def _collect_all_screenshots(test_instance, test_name):
    """
    Collect all screenshots taken during test execution.
    
    Args:
        test_instance: The test instance
        test_name: Name of the test
        
    Returns:
        List of absolute screenshot paths
    """
    screenshot_paths = []
    
    try:
        # Check if test instance has collected screenshots
        if hasattr(test_instance, '_collected_screenshots') and test_instance._collected_screenshots:
            screenshot_paths = test_instance._collected_screenshots.copy()
            logger.info(f"Found {len(screenshot_paths)} screenshots from test instance")
        else:
            # Fallback: look for screenshots taken during this test session
            # Get screenshot directory
            screenshot_dir = ScreenshotUtils._get_screenshot_directory()
            
            if screenshot_dir.exists():
                # Get all PNG files and sort by modification time
                all_screenshots = []
                for screenshot_file in screenshot_dir.glob("*.png"):
                    absolute_path = os.path.abspath(str(screenshot_file))
                    all_screenshots.append((absolute_path, os.path.getmtime(absolute_path)))
                
                # Sort by modification time (most recent first)
                all_screenshots.sort(key=lambda x: x[1], reverse=True)
                
                # Take the most recent screenshots (assuming they're from this test)
                # Limit to reasonable number to avoid performance issues
                max_screenshots = 10
                screenshot_paths = [path for path, _ in all_screenshots[:max_screenshots]]
                
                logger.info(f"Found {len(screenshot_paths)} recent screenshots")
            
            # Store collected screenshots on test instance for future reference
            if hasattr(test_instance, '_collected_screenshots'):
                test_instance._collected_screenshots = screenshot_paths
        
        # Use absolute paths for HTML report compatibility to avoid path issues
        absolute_screenshot_paths = []
        for path in screenshot_paths:
            try:
                # Convert to absolute path if not already absolute
                if os.path.isabs(path):
                    absolute_screenshot_paths.append(path)
                else:
                    absolute_path = os.path.abspath(path)
                    absolute_screenshot_paths.append(absolute_path)
            except ValueError:
                # If path conversion fails, use original path
                absolute_screenshot_paths.append(path)
        
        # Sort by modification time to get chronological order
        absolute_screenshot_paths.sort(key=lambda x: os.path.getmtime(x) if os.path.isabs(x) else os.path.getmtime(os.path.join(os.getcwd(), x)))
        
        logger.info(f"Collected {len(absolute_screenshot_paths)} screenshots for test {test_name}")
        for i, path in enumerate(absolute_screenshot_paths):
            logger.info(f"  Screenshot {i+1}: {os.path.basename(path)}")
        
        return absolute_screenshot_paths
                
    except Exception as e:
        logger.warning(f"Error collecting screenshots: {e}")
    
    return screenshot_paths


def pytest_configure(config):
    """
    Configure pytest with framework-specific settings.
    
    Args:
        config: Pytest configuration object
    """
    # Set up logging
    logger.info("Configuring pytest for test automation framework")
    
    # Get configuration values from environment variables
    test_env = os.getenv('TEST_ENVIRONMENT', ConfigManager.get('environment.default', 'dev'))
    browser = os.getenv('BROWSER', ConfigManager.get('browser.default', 'chromium'))
    headless = os.getenv('HEADLESS', 'false').lower() == 'true'
    
    # Store environment variables for use in tests
    config.test_environment = test_env
    config.browser = browser
    config.headless = headless
    
    logger.info(f"Test environment: {test_env}")
    logger.info(f"Browser: {browser}")
    logger.info(f"Headless: {headless}")


def pytest_runtest_makereport(item, call):
    """
    Hook to attach screenshots, logs, and other data to pytest-html and Allure reports.
    
    This hook is called after each test phase and allows us to attach
    screenshots and other media to the HTML report for all tests.
    
    Args:
        item: Test item
        call: Test call object containing phase information
    """
    logger.info(f"pytest_runtest_makereport called: {item.name}, phase: {call.when}")
    
    # Attach test logs to Allure
    if call.when == "call":
        try:
            import allure
            from src.utils.allure_utils import AllureStepHelper
            
            # Collect log file content if available
            log_file = Path("reports/test_logs.log")
            if log_file.exists():
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        # Read last 1000 lines to avoid huge attachments
                        lines = f.readlines()
                        recent_logs = '\n'.join(lines[-1000:]) if len(lines) > 1000 else '\n'.join(lines)
                        if recent_logs.strip():
                            AllureStepHelper.attach_logs(recent_logs, f"Test Execution Logs - {item.name}")
                except Exception as e:
                    logger.warning(f"Failed to attach log file: {e}")
        except ImportError:
            pass
        except Exception as e:
            logger.warning(f"Failed to attach logs to Allure: {e}")
    
    if call.when == "call":  # Collect all screenshots for this test
        logger.info(f"Processing CALL phase for {item.name}")
        test_status = "FAILED" if call.excinfo is not None else "PASSED"
        logger.info(f"Test {item.name} {test_status}, collecting screenshots for report")
        
        # Collect all screenshots taken during test execution
        if hasattr(item, 'instance'):
            test_instance = item.instance
            logger.info(f"Test instance found: {type(test_instance)}")
            
            # Collect all screenshots for this test
            all_screenshots = _collect_all_screenshots(test_instance, item.name)
            
            # Take final screenshot if no screenshots were found
            if not all_screenshots:
                try:
                    if hasattr(test_instance, 'driver') and test_instance.driver:
                        # Take screenshot using Selenium
                        screenshot_path = ScreenshotUtils.take_screenshot(
                            test_instance.driver, 
                            f"{item.name}_{test_status}"
                        )
                        logger.info(f"Selenium screenshot taken: {screenshot_path}")
                        all_screenshots.append(os.path.abspath(screenshot_path))
                    
                    elif hasattr(test_instance, 'page') and test_instance.page:
                        # Take screenshot using Playwright
                        screenshot_path = ScreenshotUtils.take_playwright_screenshot(
                            test_instance.page, 
                            f"{item.name}_{test_status}"
                        )
                        logger.info(f"Playwright screenshot taken: {screenshot_path}")
                        all_screenshots.append(os.path.abspath(screenshot_path))
                    
                    elif hasattr(test_instance, 'take_device_screenshot'):
                        # For Android CDP tests, device screenshots are already taken
                        # Just need to collect them
                        logger.info("Device screenshots should be collected from test instance")
                        
                except Exception as e:
                    logger.warning(f"Failed to take final screenshot: {e}")
            
            # Store all screenshot paths for later attachment
            if all_screenshots:
                # Store screenshot paths on the item for later use
                item._screenshot_paths = all_screenshots
                
                # Store screenshot paths in global storage keyed by nodeid
                _screenshot_paths[item.nodeid] = all_screenshots
                
                logger.info(f"Stored {len(all_screenshots)} screenshots for report")
                
                # Attach screenshots to Allure with step context
                try:
                    import allure
                    for i, screenshot_path in enumerate(all_screenshots):
                        if os.path.exists(screenshot_path):
                            # Get just the filename for a clean attachment name
                            attachment_name = os.path.basename(screenshot_path)
                            # Create step name with sequence number
                            step_name = f"Step {i+1}: {attachment_name.replace('.png', '').replace('_', ' ').title()}"
                            
                            # Attach with proper name and type
                            AllureStepHelper.attach_screenshot(
                                screenshot_path,
                                name=attachment_name,
                                step_name=step_name
                            )
                            logger.info(f"Screenshot attached to Allure: {attachment_name}")
                        else:
                            logger.warning(f"Screenshot file not found: {screenshot_path}")
                except ImportError:
                    logger.warning("Allure is not installed - skipping Allure attachment")
                except Exception as e:
                    logger.error(f"Failed to attach screenshots to Allure: {e}")
            else:
                logger.warning(f"No screenshots available for test: {item.name}")


def pytest_runtest_logreport(report):
    """
    Hook to transfer screenshot paths from item to report.
    
    Args:
        report: Test report object
    """
    logger.info(f"pytest_runtest_logreport called for: {report.nodeid if hasattr(report, 'nodeid') else 'unknown'}")
    
    # Transfer screenshot paths from item to report if available
    if hasattr(report, 'node') and hasattr(report.node, '_screenshot_paths'):
        report._screenshot_paths = report.node._screenshot_paths
        logger.info(f"Screenshot paths transferred to report: {len(report._screenshot_paths)} screenshots")
    else:
        # Try to find the screenshot paths from the test item
        # The item should be accessible through the report's node
        if hasattr(report, 'node'):
            item = report.node
            if hasattr(item, '_screenshot_paths'):
                report._screenshot_paths = item._screenshot_paths
                logger.info(f"Screenshot paths found on item and transferred to report: {len(report._screenshot_paths)} screenshots")
            else:
                logger.warning(f"No screenshot paths found on item for: {report.nodeid if hasattr(report, 'nodeid') else 'unknown'}")
        else:
            logger.warning(f"No node found on report for: {report.nodeid if hasattr(report, 'nodeid') else 'unknown'}")


def pytest_html_report_title(report):
    """
    Customize the HTML report title.
    
    Args:
        report: HTML report object
    """
    report.title = "Test Automation Framework - Test Results"


def pytest_html_results_table_header(cells):
    """
    Customize HTML report table headers.
    
    Args:
        cells: List of table header cells
    """
    cells.insert(1, '<th class="sortable" data-column-type="text">Environment</th>')
    cells.insert(2, '<th class="sortable" data-column-type="text">Browser</th>')
    cells.append('<th class="sortable" data-column-type="text">Screenshot</th>')


def pytest_html_results_table_row(report, cells):
    """
    Customize HTML report table rows.
    
    Args:
        report: Test report object
        cells: List of table cells
    """
    logger.info(f"pytest_html_results_table_row called for: {report.nodeid if hasattr(report, 'nodeid') else 'unknown'}")
    
    # Add environment and browser information
    environment = ConfigManager.get('environment.default', 'dev')
    browser = ConfigManager.get('browser.default', 'chromium')
    
    cells.insert(1, f'<td class="col-environment">{environment}</td>')
    cells.insert(2, f'<td class="col-browser">{browser}</td>')
    
    # Add screenshot links if available
    screenshot_paths = []
    if hasattr(report, '_screenshot_paths') and report._screenshot_paths:
        screenshot_paths = report._screenshot_paths
        logger.info(f"Found _screenshot_paths on report: {len(screenshot_paths)} screenshots")
    elif hasattr(report, 'nodeid') and report.nodeid in _screenshot_paths:
        screenshot_paths = _screenshot_paths[report.nodeid]
        logger.info(f"Found screenshot paths in global storage: {len(screenshot_paths)} screenshots")
    else:
        logger.warning(f"No screenshot paths found on report for: {report.nodeid if hasattr(report, 'nodeid') else 'unknown'}")
    
    if screenshot_paths:
        # Create enhanced screenshot gallery with better formatting
        screenshot_links = []
        for i, screenshot_path in enumerate(screenshot_paths):
            # Extract step description from filename if available
            filename = os.path.basename(screenshot_path)
            step_description = filename.replace('.png', '').replace('_', ' ').title()
            
            screenshot_link = f'''
            <div style="margin-bottom: 8px; padding: 4px; border: 1px solid #e0e0e0; border-radius: 4px; background: #f9f9f9;">
                <a href="{screenshot_path}" target="_blank" style="text-decoration: none; color: #007bff;">
                    <img src="{screenshot_path}" 
                         style="max-width: 80px; max-height: 60px; border: 1px solid #ddd; border-radius: 3px; cursor: pointer; display: block; margin: 0 auto;" 
                         title="Click to view full size screenshot - {step_description}" />
                    <div style="text-align: center; margin-top: 2px;">
                        <small style="font-size: 9px; color: #666; font-weight: bold;">Step {i+1}</small>
                        <br>
                        <small style="font-size: 8px; color: #888; max-width: 80px; display: inline-block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" 
                               title="{step_description}">{step_description[:12]}{'...' if len(step_description) > 12 else ''}</small>
                    </div>
                </a>
            </div>
            '''
            screenshot_links.append(screenshot_link)
        
        screenshot_html = f'''
        <div style="max-height: 300px; overflow-y: auto; padding: 5px; background: #fafafa; border-radius: 4px;">
            <div style="text-align: center; margin-bottom: 8px; font-size: 10px; color: #666; font-weight: bold;">
                📸 Screenshots ({len(screenshot_paths)})
            </div>
            {''.join(screenshot_links)}
        </div>
        '''
        cells.append(f'<td class="col-screenshot">{screenshot_html}</td>')
        logger.info(f"Enhanced screenshot gallery added to HTML report: {len(screenshot_paths)} screenshots")
    else:
        cells.append('<td class="col-screenshot" style="text-align: center; color: #999; font-style: italic;">No screenshots</td>')
        logger.warning(f"No screenshots available for test")


def pytest_html_results_table_html(report, data):
    """
    Add screenshot to HTML report using extras and custom HTML content.
    
    Args:
        report: Test report object
        data: List of HTML content
    """
    # Add screenshots if available
    screenshot_paths = []
    if hasattr(report, '_screenshot_paths') and report._screenshot_paths:
        screenshot_paths = report._screenshot_paths
    elif hasattr(report, 'nodeid') and report.nodeid in _screenshot_paths:
        screenshot_paths = _screenshot_paths[report.nodeid]
    
    if screenshot_paths and pytest_html:
        # Add all screenshots to extras
        if not hasattr(report, 'extra'):
            report.extra = []
        for screenshot_path in screenshot_paths:
            # Convert relative path to absolute for pytest_html.extras.image
            if not os.path.isabs(screenshot_path):
                absolute_path = os.path.abspath(screenshot_path)
            else:
                absolute_path = screenshot_path
            report.extra.append(pytest_html.extras.image(absolute_path))
        logger.info(f"Screenshots added to HTML report: {len(screenshot_paths)} screenshots")
    
    # Add custom HTML content
    if report.passed:
        data.append('<div class="test-passed">✅ Test Passed</div>')
    elif report.failed:
        data.append('<div class="test-failed">❌ Test Failed</div>')
        data.append('<div class="failure-info">Check screenshot and logs for details</div>')


def pytest_sessionstart(session):
    """
    Called after the Session object has been created and before performing collection.
    
    Args:
        session: Pytest session object
    """
    logger.info("Starting test session")
    
    # Ensure reports directory exists
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    
    # Ensure screenshots directory exists using ConfigManager to avoid duplication
    screenshots_dir = Path(ConfigManager.get_screenshot_dir())
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Reports directory: {reports_dir.absolute()}")
    logger.info(f"Screenshots directory: {screenshots_dir.absolute()}")
    
    # Attach test environment information to Allure
    try:
        attach_test_environment_info()
    except Exception as e:
        logger.warning(f"Failed to attach test environment info: {e}")


def pytest_sessionfinish(session, exitstatus):
    """
    Called after whole test run finished, right before returning the exit status.
    
    Args:
        session: Pytest session object
        exitstatus: Exit status code
    """
    logger.info(f"Test session finished with exit status: {exitstatus}")
    
    # Log summary statistics
    total_tests = session.testscollected if hasattr(session, 'testscollected') else 0
    
    # Count test results properly using pytest's internal reporting
    passed_tests = 0
    failed_tests = 0
    skipped_tests = 0
    
    # Method 1: Access through session's reporter stats
    if hasattr(session, 'reporter') and hasattr(session.reporter, 'stats'):
        stats = session.reporter.stats
        passed_tests = len(stats.get('passed', []))
        failed_tests = len(stats.get('failed', []))
        skipped_tests = len(stats.get('skipped', []))
        logger.info("Used session.reporter.stats for counting")
    
    # Method 2: Access through session items with rep_call
    elif hasattr(session, 'items'):
        for item in session.items:
            if hasattr(item, 'rep_call') and item.rep_call:
                if item.rep_call.passed:
                    passed_tests += 1
                elif item.rep_call.failed:
                    failed_tests += 1
                elif item.rep_call.skipped:
                    skipped_tests += 1
        logger.info("Used item.rep_call for counting")
    
    # Method 3: Use pytest's built-in exit status to infer results
    else:
        # If exit status is 0, all tests passed
        # If exit status is 1, some tests failed
        # If exit status is 2, there were errors
        if exitstatus == 0:
            passed_tests = total_tests
        logger.info("Used exit status inference for counting")
    
    logger.info(f"Total tests: {total_tests}")
    logger.info(f"Passed: {passed_tests}")
    logger.info(f"Failed: {failed_tests}")
    logger.info(f"Skipped: {skipped_tests}")


@pytest.fixture(scope="session", autouse=True)
def attach_result_files_to_allure():
    """
    Session-scoped fixture to attach CSV and Excel result files to Allure report.
    This fixture runs after all tests complete and attaches the result files.
    """
    yield  # Run all tests first
    
    # Attach CSV and Excel result files to Allure report after all tests complete
    try:
        import allure
        from src.utils.allure_utils import AllureStepHelper
        
        # Paths to result files
        project_root = Path(__file__).parent
        invalid_csv_path = project_root / "reports" / "invalid_questions_test_results.csv"
        valid_excel_path = project_root / "reports" / "valid_questions_test_results.xlsx"
        
        # Attach invalid questions CSV file if it exists
        if invalid_csv_path.exists():
            try:
                with allure.step("Attach Invalid Questions Test Results"):
                    AllureStepHelper.attach_file(
                        str(invalid_csv_path),
                        name="Invalid Questions Test Results (CSV)",
                        attachment_type=None  # Auto-detect (will use TEXT for CSV)
                    )
                    logger.info(f"Attached invalid questions CSV to Allure: {invalid_csv_path}")
            except Exception as e:
                logger.warning(f"Failed to attach invalid questions CSV to Allure: {e}")
        else:
            logger.info(f"Invalid questions CSV file not found: {invalid_csv_path}")
        
        # Attach valid questions Excel file if it exists
        if valid_excel_path.exists():
            try:
                with allure.step("Attach Valid Questions Test Results"):
                    # Excel files will be attached as TEXT type (Allure doesn't have native Excel support)
                    AllureStepHelper.attach_file(
                        str(valid_excel_path),
                        name="Valid Questions Test Results (Excel)",
                        attachment_type=None  # Auto-detect (will use TEXT for Excel)
                    )
                    logger.info(f"Attached valid questions Excel to Allure: {valid_excel_path}")
            except Exception as e:
                logger.warning(f"Failed to attach valid questions Excel to Allure: {e}")
        else:
            logger.info(f"Valid questions Excel file not found: {valid_excel_path}")
            
    except ImportError:
        logger.warning("Allure is not installed - skipping CSV/Excel attachment")
    except Exception as e:
        logger.warning(f"Failed to attach result files to Allure: {e}")


# Import pytest_html for extras functionality
try:
    import pytest_html
except ImportError:
    logger.warning("pytest-html not available, screenshot attachment may not work properly")
    pytest_html = None
