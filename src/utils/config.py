import os
import json
from src.utils.logger import get_logger

logger = get_logger()

def load_config(config_path=None):
    """
    Load configuration from a JSON file
    
    Args:
        config_path (str, optional): Path to config file. If None, use default path.
        
    Returns:
        dict: Configuration dictionary
    """
    if not config_path:
        # Default config path is in the config directory
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                  'config', 'config.json')
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except FileNotFoundError:
        logger.warning(f"Config file not found at {config_path}, using default configuration")
        return get_default_config()
    except json.JSONDecodeError:
        logger.error(f"Error parsing config file at {config_path}, using default configuration")
        return get_default_config()
    except Exception as e:
        logger.error(f"Error loading config: {str(e)}, using default configuration")
        return get_default_config()

def get_default_config():
    """
    Return default configuration
    
    Returns:
        dict: Default configuration dictionary
    """
    return {
        "max_retries": 3,
        "retry_delay": 5,
        "platforms": {
            "example_web": {
                "type": "web",
                "url": "https://example.com/checkin",
                "schedule_type": "daily",
                "time_range": {
                    "start": "09:00",
                    "end": "10:00"
                },
                "credentials": {
                    "username": "",
                    "password": ""
                },
                "selectors": {
                    "login": {
                        "username_field": "#username",
                        "password_field": "#password",
                        "submit_button": "#login-button"
                    },
                    "checkin_button": "#checkin-button",
                    "success_indicator": ".success-message"
                },
                "options": {
                    "headless": true,
                    "page_load_delay": 3,
                    "login_delay": 5,
                    "element_timeout": 10,
                    "verification_timeout": 10,
                    "action_delay": 3
                }
            }
        }
    }

def save_config(config, config_path=None):
    """
    Save configuration to a JSON file
    
    Args:
        config (dict): Configuration to save
        config_path (str, optional): Path to save config. If None, use default path.
        
    Returns:
        bool: True if successful, False otherwise
    """
    if not config_path:
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                  'config', 'config.json')
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Configuration saved to {config_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving config: {str(e)}")
        return False
