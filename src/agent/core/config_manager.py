"""
Configuration Manager - Handles loading and managing agent configuration
"""

import logging
import os
import yaml
from typing import Dict, Any
from pathlib import Path
from dotenv import load_dotenv


class ConfigManager:
    """Manages agent configuration from files and environment variables."""
    
    def __init__(self, config_path: str = "config/agent_config.yaml"):
        self.config_path = config_path
        self.logger = logging.getLogger(__name__)
        self._config = {}
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file and environment variables."""
        try:
            # Load environment variables from .env file
            load_dotenv()
            
            # Load base configuration from YAML file
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as file:
                    self._config = yaml.safe_load(file) or {}
                self.logger.info(f"Loaded configuration from {self.config_path}")
            else:
                self.logger.warning(f"Configuration file {self.config_path} not found, using defaults")
                self._config = self._get_default_config()
            
            # Override with environment variables
            self._apply_environment_overrides()
            
            # Validate configuration
            self._validate_config()
            
            return self._config
            
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            raise
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration values."""
        return {
            'platform': {
                'type': 'trello'  # Default to Trello for easier local setup
            },
            'trello': {
                'api_key': '',
                'token': '',
                'board_id': ''
            },
            'jira': {
                'server_url': 'https://your-company.atlassian.net',
                'username': '',
                'api_token': '',
                'project_key': 'PROJ'
            },
            'monitoring': {
                'watch_paths': ['.'],
                'file_patterns': ['*.py', '*.js', '*.java', '*.cs', '*.cpp', '*.ts', '*.tsx'],
                'ignore_patterns': ['node_modules', '.git', '__pycache__', '.vscode', '.idea'],
                'update_interval': 30,  # minutes
                'significant_change_threshold': 3
            },
            'analysis': {
                'significant_change_threshold': 3,
                'progress_keywords': [
                    'implement', 'add', 'create', 'build', 'develop', 'code',
                    'fix', 'resolve', 'solve', 'debug', 'patch',
                    'test', 'verify', 'validate', 'check',
                    'refactor', 'optimize', 'improve', 'enhance',
                    'update', 'modify', 'change', 'edit'
                ]
            },
            'notifications': {
                'enabled': False,
                'stakeholders': [],
                'update_frequency': 'hourly',
                'email': {
                    'enabled': False,
                    'smtp_server': 'smtp.gmail.com',
                    'smtp_port': 587,
                    'username': '',
                    'password': ''
                },
                'slack': {
                    'enabled': False,
                    'webhook_url': ''
                }
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/agent.log',
                'max_size_mb': 10,
                'backup_count': 5
            }
        }
    
    def _apply_environment_overrides(self) -> None:
        """Apply environment variable overrides to configuration."""
        try:
            # Platform selection
            if os.getenv('PLATFORM_TYPE'):
                self._config.setdefault('platform', {})['type'] = os.getenv('PLATFORM_TYPE')
            
            # Trello configuration from environment
            if os.getenv('TRELLO_API_KEY'):
                self._config.setdefault('trello', {})['api_key'] = os.getenv('TRELLO_API_KEY')
            
            if os.getenv('TRELLO_TOKEN'):
                self._config.setdefault('trello', {})['token'] = os.getenv('TRELLO_TOKEN')
            
            if os.getenv('TRELLO_BOARD_ID'):
                self._config.setdefault('trello', {})['board_id'] = os.getenv('TRELLO_BOARD_ID')
            
            # JIRA configuration from environment
            if os.getenv('JIRA_SERVER_URL'):
                self._config.setdefault('jira', {})['server_url'] = os.getenv('JIRA_SERVER_URL')
            
            if os.getenv('JIRA_USERNAME'):
                self._config.setdefault('jira', {})['username'] = os.getenv('JIRA_USERNAME')
            
            if os.getenv('JIRA_API_TOKEN'):
                self._config.setdefault('jira', {})['api_token'] = os.getenv('JIRA_API_TOKEN')
            
            if os.getenv('JIRA_PROJECT_KEY'):
                self._config.setdefault('jira', {})['project_key'] = os.getenv('JIRA_PROJECT_KEY')
            
            # Monitoring configuration
            if os.getenv('MONITOR_UPDATE_INTERVAL'):
                try:
                    interval = int(os.getenv('MONITOR_UPDATE_INTERVAL'))
                    self._config.setdefault('monitoring', {})['update_interval'] = interval
                except ValueError:
                    self.logger.warning("Invalid MONITOR_UPDATE_INTERVAL value, using default")
            
            # Notification configuration
            if os.getenv('NOTIFICATION_ENABLED'):
                enabled = os.getenv('NOTIFICATION_ENABLED').lower() in ['true', '1', 'yes']
                self._config.setdefault('notifications', {})['enabled'] = enabled
            
            if os.getenv('STAKEHOLDER_EMAILS'):
                emails = [email.strip() for email in os.getenv('STAKEHOLDER_EMAILS').split(',')]
                self._config.setdefault('notifications', {})['stakeholders'] = emails
            
            # Email configuration
            if os.getenv('EMAIL_SMTP_SERVER'):
                self._config.setdefault('notifications', {}).setdefault('email', {})['smtp_server'] = os.getenv('EMAIL_SMTP_SERVER')
            
            if os.getenv('EMAIL_USERNAME'):
                self._config.setdefault('notifications', {}).setdefault('email', {})['username'] = os.getenv('EMAIL_USERNAME')
            
            if os.getenv('EMAIL_PASSWORD'):
                self._config.setdefault('notifications', {}).setdefault('email', {})['password'] = os.getenv('EMAIL_PASSWORD')
            
            # Slack configuration
            if os.getenv('SLACK_WEBHOOK_URL'):
                self._config.setdefault('notifications', {}).setdefault('slack', {})['webhook_url'] = os.getenv('SLACK_WEBHOOK_URL')
            
            self.logger.debug("Applied environment variable overrides")
            
        except Exception as e:
            self.logger.error(f"Failed to apply environment overrides: {e}")
    
    def _validate_config(self) -> None:
        """Validate configuration values."""
        try:
            # Validate platform configuration
            platform_type = self._config.get('platform', {}).get('type', 'trello')
            
            if platform_type == 'jira':
                # Validate JIRA configuration
                jira_config = self._config.get('jira', {})
                if not jira_config.get('server_url'):
                    raise ValueError("JIRA server URL is required")
                
                if not jira_config.get('username'):
                    raise ValueError("JIRA username is required")
                
                if not jira_config.get('api_token'):
                    raise ValueError("JIRA API token is required")
                    
            elif platform_type == 'trello':
                # Validate Trello configuration
                trello_config = self._config.get('trello', {})
                if not trello_config.get('api_key'):
                    raise ValueError("Trello API key is required")
                
                if not trello_config.get('token'):
                    raise ValueError("Trello token is required")
                
                if not trello_config.get('board_id'):
                    raise ValueError("Trello board ID is required")
                    
            else:
                raise ValueError(f"Unsupported platform type: {platform_type}")
            
            # Validate monitoring configuration
            monitoring_config = self._config.get('monitoring', {})
            update_interval = monitoring_config.get('update_interval', 30)
            if not isinstance(update_interval, int) or update_interval < 1:
                raise ValueError("Update interval must be a positive integer")
            
            # Validate file patterns
            file_patterns = monitoring_config.get('file_patterns', [])
            if not isinstance(file_patterns, list):
                raise ValueError("File patterns must be a list")
            
            # Validate notification configuration if enabled
            notifications_config = self._config.get('notifications', {})
            if notifications_config.get('enabled'):
                email_config = notifications_config.get('email', {})
                slack_config = notifications_config.get('slack', {})
                
                if not email_config.get('enabled') and not slack_config.get('enabled'):
                    self.logger.warning("Notifications enabled but no channels configured")
            
            self.logger.debug("Configuration validation passed")
            
        except Exception as e:
            self.logger.error(f"Configuration validation failed: {e}")
            raise
    
    def save_config(self, config_path: str = None) -> None:
        """Save current configuration to file."""
        try:
            save_path = config_path or self.config_path
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            with open(save_path, 'w') as file:
                yaml.dump(self._config, file, default_flow_style=False, indent=2)
            
            self.logger.info(f"Configuration saved to {save_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")
            raise
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self._config.copy()
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """Update configuration with new values."""
        try:
            self._deep_update(self._config, updates)
            self._validate_config()
            self.logger.info("Configuration updated successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to update configuration: {e}")
            raise
    
    def _deep_update(self, base_dict: Dict, update_dict: Dict) -> None:
        """Recursively update nested dictionary."""
        for key, value in update_dict.items():
            if isinstance(value, dict) and key in base_dict and isinstance(base_dict[key], dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value
