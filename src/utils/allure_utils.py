"""
Enhanced Allure Reporting Utilities

This module provides utilities for better Allure report generation including:
- Structured step definitions
- Log attachment helpers
- Screenshot attachment with step context
- Dynamic parameter attachment
- Test result enhancement
"""

import allure
import os
import logging
from typing import Optional, Any, Dict, List
from datetime import datetime
from pathlib import Path
from loguru import logger
from contextlib import contextmanager
from functools import wraps


class AllureStepHelper:
    """Helper class for creating structured Allure steps with attachments."""
    
    @staticmethod
    @contextmanager
    def step(step_name: str, attach_logs: bool = True, attach_screenshot: bool = False):
        """
        Context manager for creating Allure steps with automatic log and screenshot attachment.
        
        Args:
            step_name: Name of the step to display in Allure
            attach_logs: Whether to attach logs captured during this step
            attach_screenshot: Whether to take and attach a screenshot at step end
        
        Example:
            with AllureStepHelper.step("Login to application"):
                login_page.login(username, password)
        """
        log_capture = None
        if attach_logs:
            log_capture = LogCapture()
            log_capture.start()
        
        try:
            with allure.step(step_name):
                yield
                
                # Attach logs if enabled
                if attach_logs and log_capture:
                    logs = log_capture.stop()
                    if logs:
                        allure.attach(
                            logs,
                            name=f"{step_name} - Logs",
                            attachment_type=allure.attachment_type.TEXT
                        )
                
                # Attach screenshot if enabled
                if attach_screenshot:
                    # This would need to be implemented based on your test framework
                    pass
                    
        except Exception as e:
            # Attach error information
            error_info = f"Step '{step_name}' failed with error: {str(e)}\n"
            if log_capture:
                logs = log_capture.stop()
                if logs:
                    error_info += f"\nLogs:\n{logs}"
            
            allure.attach(
                error_info,
                name=f"{step_name} - Error Details",
                attachment_type=allure.attachment_type.TEXT
            )
            raise
    
    @staticmethod
    def attach_text(text: str, name: str = "Text Attachment"):
        """
        Attach text content to Allure report.
        
        Args:
            text: Text content to attach
            name: Name for the attachment
        """
        allure.attach(
            text,
            name=name,
            attachment_type=allure.attachment_type.TEXT
        )
    
    @staticmethod
    def attach_json(data: Any, name: str = "JSON Attachment"):
        """
        Attach JSON data to Allure report.
        
        Args:
            data: Data to serialize as JSON
            name: Name for the attachment
        """
        import json
        json_str = json.dumps(data, indent=2, default=str)
        allure.attach(
            json_str,
            name=name,
            attachment_type=allure.attachment_type.JSON
        )
    
    @staticmethod
    def attach_file(file_path: str, name: Optional[str] = None, attachment_type: Optional[allure.attachment_type] = None):
        """
        Attach a file to Allure report.
        
        Args:
            file_path: Path to the file to attach
            name: Name for the attachment (defaults to filename)
            attachment_type: Type of attachment (auto-detected if None)
        """
        if not os.path.exists(file_path):
            logger.warning(f"File not found for attachment: {file_path}")
            return
        
        if name is None:
            name = os.path.basename(file_path)
        
        if attachment_type is None:
            # Auto-detect attachment type based on extension
            ext = os.path.splitext(file_path)[1].lower()
            type_map = {
                '.png': allure.attachment_type.PNG,
                '.jpg': allure.attachment_type.JPG,
                '.jpeg': allure.attachment_type.JPG,
                '.json': allure.attachment_type.JSON,
                '.xml': allure.attachment_type.XML,
                '.html': allure.attachment_type.HTML,
                '.txt': allure.attachment_type.TEXT,
                '.log': allure.attachment_type.TEXT,
                '.csv': allure.attachment_type.TEXT,  # CSV files as TEXT
                '.xlsx': allure.attachment_type.TEXT,  # Excel files as TEXT
                '.xls': allure.attachment_type.TEXT,  # Excel files as TEXT
            }
            attachment_type = type_map.get(ext, allure.attachment_type.TEXT)
        
        allure.attach.file(
            file_path,
            name=name,
            attachment_type=attachment_type
        )
    
    @staticmethod
    def attach_screenshot(screenshot_path: str, name: Optional[str] = None, step_name: Optional[str] = None):
        """
        Attach screenshot with step context.
        
        Args:
            screenshot_path: Path to screenshot file
            name: Name for the attachment
            step_name: Optional step name to include in attachment name
        """
        if not os.path.exists(screenshot_path):
            logger.warning(f"Screenshot not found: {screenshot_path}")
            return
        
        if name is None:
            name = os.path.basename(screenshot_path)
            if step_name:
                name = f"{step_name} - {name}"
        
        allure.attach.file(
            screenshot_path,
            name=name,
            attachment_type=allure.attachment_type.PNG
        )
    
    @staticmethod
    def attach_logs(log_content: str, step_name: Optional[str] = None):
        """
        Attach log content to Allure report.
        
        Args:
            log_content: Log content to attach
            step_name: Optional step name to include in attachment name
        """
        name = "Test Logs"
        if step_name:
            name = f"{step_name} - Logs"
        
        allure.attach(
            log_content,
            name=name,
            attachment_type=allure.attachment_type.TEXT
        )
    
    @staticmethod
    def add_parameter(name: str, value: Any, mode: str = "visible"):
        """
        Add dynamic parameter to test result.
        
        Args:
            name: Parameter name
            value: Parameter value
            mode: Parameter mode ('visible'/'default', 'hidden', 'masked')
        """
        try:
            from allure_commons.types import ParameterMode
            
            mode_map = {
                'visible': ParameterMode.DEFAULT,
                'default': ParameterMode.DEFAULT,
                'hidden': ParameterMode.HIDDEN,
                'masked': ParameterMode.MASKED
            }
            
            allure.dynamic.parameter(
                name,
                str(value),
                mode=mode_map.get(mode, ParameterMode.DEFAULT)
            )
        except ImportError:
            # Fallback if ParameterMode is not available
            allure.dynamic.parameter(name, str(value))
    
    @staticmethod
    def add_description(text: str, html: bool = False):
        """
        Add dynamic description to test result.
        
        Args:
            text: Description text
            html: Whether the text is HTML
        """
        if html:
            allure.dynamic.description_html(text)
        else:
            allure.dynamic.description(text)


class LogCapture:
    """Capture logs during test execution for Allure attachment."""
    
    def __init__(self):
        self.logs = []
        self.handler = None
    
    def start(self):
        """Start capturing logs."""
        self.logs = []
        
        # Create a custom handler that captures log messages
        class LogCaptureHandler(logging.Handler):
            def __init__(self, capture_instance):
                super().__init__()
                self.capture_instance = capture_instance
                self.setFormatter(logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                ))
            
            def emit(self, record):
                self.capture_instance.logs.append(self.format(record))
        
        # Add handler to root logger
        self.handler = LogCaptureHandler(self)
        logging.root.addHandler(self.handler)
    
    def stop(self) -> str:
        """Stop capturing logs and return captured content."""
        if self.handler:
            logging.root.removeHandler(self.handler)
            self.handler = None
        
        return '\n'.join(self.logs)


def step(step_name: str, attach_logs: bool = True, attach_screenshot: bool = False):
    """
    Decorator for creating Allure steps.
    
    Args:
        step_name: Name of the step (can include placeholders like {arg_name})
        attach_logs: Whether to attach logs captured during this step
        attach_screenshot: Whether to take and attach a screenshot at step end
    
    Example:
        @step("Login with username: {username}")
        def login(username, password):
            # login logic
            pass
    """
    def decorator(func):
        @wraps(func)
        @allure.step(step_name)
        def wrapper(*args, **kwargs):
            log_capture = None
            if attach_logs:
                log_capture = LogCapture()
                log_capture.start()
            
            try:
                result = func(*args, **kwargs)
                
                # Attach logs if enabled
                if attach_logs and log_capture:
                    logs = log_capture.stop()
                    if logs:
                        AllureStepHelper.attach_logs(logs, step_name)
                
                return result
            except Exception as e:
                # Attach error information
                if log_capture:
                    logs = log_capture.stop()
                    if logs:
                        error_info = f"Error in step '{step_name}': {str(e)}\n\nLogs:\n{logs}"
                        AllureStepHelper.attach_text(error_info, f"{step_name} - Error")
                raise
        
        return wrapper
    return decorator


def attach_test_environment_info():
    """Attach test environment information to Allure report."""
    import sys
    from src.core.config_manager import ConfigManager
    
    env_info = {
        "Python Version": sys.version,
        "Platform": sys.platform,
        "Test Environment": ConfigManager.get('environment.default', 'dev'),
        "Browser": ConfigManager.get('browser.default', 'chromium'),
        "Timestamp": datetime.now().isoformat(),
    }
    
    # Add device info if available
    try:
        from src.core.android_cdp_manager import AndroidCDPManager
        if AndroidCDPManager.is_initialized():
            device_info = AndroidCDPManager.get_device_info()
            env_info["Device ID"] = device_info.get('device_id', 'N/A')
            env_info["Device Model"] = device_info.get('model', 'N/A')
            env_info["Android Version"] = device_info.get('version', 'N/A')
    except Exception:
        pass
    
    AllureStepHelper.attach_json(env_info, "Test Environment Information")


def attach_test_summary(passed: int, failed: int, skipped: int, total: int, duration: float):
    """
    Attach test execution summary to Allure report.
    
    Args:
        passed: Number of passed tests
        failed: Number of failed tests
        skipped: Number of skipped tests
        total: Total number of tests
        duration: Total execution duration in seconds
    """
    summary = f"""
Test Execution Summary
======================
Total Tests: {total}
Passed: {passed}
Failed: {failed}
Skipped: {skipped}
Success Rate: {(passed/total*100):.1f}%
Duration: {duration:.2f} seconds
Execution Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    AllureStepHelper.attach_text(summary, "Test Execution Summary")

