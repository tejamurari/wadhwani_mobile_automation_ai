"""
Session Manager for Android CDP Testing

This module provides session management capabilities to maintain login state
and avoid repeated logins across test instances.
"""

import time
import json
import os
from typing import Optional, Dict, Any, List
from loguru import logger
from playwright.sync_api import Browser, BrowserContext, Page

from src.core.android_cdp_manager import AndroidCDPManager
from src.core.config_manager import ConfigManager


class SessionManager:
    """Manages session state and login persistence for Android CDP tests."""

    _instance = None
    _session_data: Dict[str, Any] = {}
    _login_state: Dict[str, bool] = {}
    _session_file: str = "session_state.json"

    def __new__(cls):
        """Singleton pattern for session management."""
        if cls._instance is None:
            cls._instance = super(SessionManager, cls).__new__(cls)
        return cls._instance

    @classmethod
    def initialize(cls) -> None:
        """Initialize session manager and load existing session data."""
        instance = cls()
        instance._load_session_data()
        logger.info("Session Manager initialized")

    @classmethod
    def is_logged_in(cls, session_key: str = "default") -> bool:
        """
        Check if user is logged in for a specific session.
        
        Args:
            session_key: Unique identifier for the session
            
        Returns:
            True if logged in
        """
        instance = cls()
        return instance._login_state.get(session_key, False)

    @classmethod
    def set_login_state(cls, logged_in: bool, session_key: str = "default") -> None:
        """
        Set login state for a session.
        
        Args:
            logged_in: Whether user is logged in
            session_key: Unique identifier for the session
        """
        instance = cls()
        instance._login_state[session_key] = logged_in
        instance._save_session_data()
        logger.info(f"Login state set to {logged_in} for session: {session_key}")

    @classmethod
    def check_login_state_from_page(cls, page: Page, session_key: str = "default") -> bool:
        """
        Check login state by examining the current page.
        
        Args:
            page: Playwright page instance
            session_key: Unique identifier for the session
            
        Returns:
            True if logged in based on page content
        """
        try:
            # Check if we're on a logged-in page (not login page)
            current_url = page.url
            logger.info(f"Checking login state from URL: {current_url}")
            
            # If we're on login page, we're not logged in
            if "login" in current_url.lower():
                logger.info("On login page - not logged in")
                return False
            
            # Check for login indicators in the page
            login_indicators = [
                # Look for elements that indicate logged-in state
                ".user-menu",
                ".logout-button", 
                ".user-profile",
                ".dashboard",
                ".venture-box",  # AI chatbot container
                "[data-testid*='user']",
                "[class*='user']",
                "[class*='profile']"
            ]
            
            for indicator in login_indicators:
                try:
                    element = page.query_selector(indicator)
                    if element and element.is_visible():
                        logger.info(f"Found login indicator: {indicator}")
                        cls.set_login_state(True, session_key)
                        return True
                except Exception:
                    continue
            
            # Check for absence of login form
            login_form_selectors = [
                "form[action*='login']",
                "input[type='tel']",  # Phone input
                "input[name*='phone']",
                ".login-form",
                ".auth-form"
            ]
            
            login_form_found = False
            for selector in login_form_selectors:
                try:
                    element = page.query_selector(selector)
                    if element and element.is_visible():
                        login_form_found = True
                        break
                except Exception:
                    continue
            
            if not login_form_found:
                logger.info("No login form found - likely logged in")
                cls.set_login_state(True, session_key)
                return True
            
            logger.info("Login state unclear from page content")
            return False
            
        except Exception as e:
            logger.error(f"Error checking login state from page: {str(e)}")
            return False

    @classmethod
    def get_session_data(cls, session_key: str = "default") -> Dict[str, Any]:
        """
        Get session data for a specific session.
        
        Args:
            session_key: Unique identifier for the session
            
        Returns:
            Session data dictionary
        """
        instance = cls()
        return instance._session_data.get(session_key, {})

    @classmethod
    def set_session_data(cls, data: Dict[str, Any], session_key: str = "default") -> None:
        """
        Set session data for a specific session.
        
        Args:
            data: Session data to store
            session_key: Unique identifier for the session
        """
        instance = cls()
        instance._session_data[session_key] = data
        instance._save_session_data()
        logger.info(f"Session data updated for: {session_key}")

    @classmethod
    def clear_session(cls, session_key: str = "default") -> None:
        """
        Clear session data and login state.
        
        Args:
            session_key: Unique identifier for the session
        """
        instance = cls()
        if session_key in instance._login_state:
            del instance._login_state[session_key]
        if session_key in instance._session_data:
            del instance._session_data[session_key]
        instance._save_session_data()
        logger.info(f"Session cleared for: {session_key}")

    @classmethod
    def clear_all_sessions(cls) -> None:
        """Clear all session data."""
        instance = cls()
        instance._login_state.clear()
        instance._session_data.clear()
        instance._save_session_data()
        logger.info("All sessions cleared")

    def _load_session_data(self) -> None:
        """Load session data from file."""
        try:
            if os.path.exists(self._session_file):
                with open(self._session_file, 'r') as f:
                    data = json.load(f)
                    self._login_state = data.get('login_state', {})
                    self._session_data = data.get('session_data', {})
                logger.info(f"Loaded session data: {len(self._login_state)} sessions")
            else:
                logger.info("No existing session data found")
        except Exception as e:
            logger.error(f"Error loading session data: {str(e)}")
            self._login_state = {}
            self._session_data = {}

    def _save_session_data(self) -> None:
        """Save session data to file."""
        try:
            data = {
                'login_state': self._login_state,
                'session_data': self._session_data,
                'last_updated': time.time()
            }
            with open(self._session_file, 'w') as f:
                json.dump(data, f, indent=2)
            logger.debug("Session data saved")
        except Exception as e:
            logger.error(f"Error saving session data: {str(e)}")

    @classmethod
    def get_active_sessions(cls) -> List[str]:
        """
        Get list of active session keys.
        
        Returns:
            List of active session keys
        """
        instance = cls()
        return list(instance._login_state.keys())

    @classmethod
    def save_storage_state(cls, context, session_key: str = "default") -> None:
        """
        Save Playwright storage state (cookies + localStorage) for session persistence.
        
        Args:
            context: Playwright BrowserContext instance
            session_key: Unique identifier for the session
        """
        try:
            storage_file = f"storage_state_{session_key}.json"
            context.storage_state(path=storage_file)
            logger.info(f"✅ Storage state saved to {storage_file}")
            
            # Update session data
            session_data = cls.get_session_data(session_key)
            session_data['storage_state_file'] = storage_file
            session_data['storage_saved_at'] = time.time()
            cls.set_session_data(session_data, session_key)
            
        except Exception as e:
            logger.error(f"Failed to save storage state: {str(e)}")

    @classmethod
    def load_storage_state(cls, session_key: str = "default") -> Optional[str]:
        """
        Get path to saved storage state file.
        
        Args:
            session_key: Unique identifier for the session
            
        Returns:
            Path to storage state file or None if not found
        """
        try:
            session_data = cls.get_session_data(session_key)
            storage_file = session_data.get('storage_state_file')
            
            if storage_file and os.path.exists(storage_file):
                logger.info(f"✅ Storage state file found: {storage_file}")
                return storage_file
            else:
                logger.info("No storage state file found")
                return None
                
        except Exception as e:
            logger.error(f"Failed to load storage state: {str(e)}")
            return None

    @classmethod
    def clear_storage_state(cls, session_key: str = "default") -> None:
        """
        Clear saved storage state file.
        
        Args:
            session_key: Unique identifier for the session
        """
        try:
            session_data = cls.get_session_data(session_key)
            storage_file = session_data.get('storage_state_file')
            
            if storage_file and os.path.exists(storage_file):
                os.remove(storage_file)
                logger.info(f"✅ Storage state file removed: {storage_file}")
            
            # Clear from session data
            if 'storage_state_file' in session_data:
                del session_data['storage_state_file']
            if 'storage_saved_at' in session_data:
                del session_data['storage_saved_at']
            cls.set_session_data(session_data, session_key)
            
        except Exception as e:
            logger.error(f"Failed to clear storage state: {str(e)}")
