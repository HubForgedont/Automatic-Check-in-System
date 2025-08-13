import time
import random
from src.utils.logger import get_logger
from src.utils.config import load_config
from src.platforms.web_platform import WebPlatform
from src.platforms.app_platform import AppPlatform

logger = get_logger()

class CheckInManager:
    def __init__(self, config_path=None):
        self.config = load_config(config_path)
        self.platforms = {}
        self._initialize_platforms()

    def _initialize_platforms(self):
        """Initialize all platforms from config"""
        for platform_name, platform_config in self.config.get('platforms', {}).items():
            platform_type = platform_config.get('type')
            
            if platform_type == 'web':
                self.platforms[platform_name] = WebPlatform(platform_name, platform_config)
            elif platform_type == 'app':
                self.platforms[platform_name] = AppPlatform(platform_name, platform_config)
            else:
                logger.warning(f"Unknown platform type: {platform_type} for {platform_name}")

    def check_in(self, platform_name=None):
        """
        Perform check-in for specified platform or all platforms
        
        Args:
            platform_name (str, optional): Name of platform to check in. If None, check in all platforms.
        """
        if platform_name:
            if platform_name in self.platforms:
                self._perform_check_in(platform_name, self.platforms[platform_name])
            else:
                logger.error(f"Platform {platform_name} not found")
        else:
            for name, platform in self.platforms.items():
                self._perform_check_in(name, platform)

    def _perform_check_in(self, name, platform):
        """Execute check-in for a specific platform with retry logic"""
        max_retries = self.config.get('max_retries', 3)
        retry_delay = self.config.get('retry_delay', 5)
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Checking in to {name} (Attempt {attempt+1}/{max_retries})")
                result = platform.check_in()
                
                if result.get('success'):
                    logger.info(f"Successfully checked in to {name}: {result.get('message', '')}")
                    return True
                else:
                    logger.warning(f"Check-in to {name} failed: {result.get('message', 'Unknown error')}")
            
            except Exception as e:
                logger.error(f"Error checking in to {name}: {str(e)}")
            
            # Only delay if we're going to retry
            if attempt < max_retries - 1:
                jitter = random.uniform(0.5, 1.5)
                sleep_time = retry_delay * jitter
                logger.info(f"Retrying in {sleep_time:.2f} seconds...")
                time.sleep(sleep_time)
        
        logger.error(f"Failed to check in to {name} after {max_retries} attempts")
        return False
