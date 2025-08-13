from abc import ABC, abstractmethod
from src.utils.logger import get_logger

logger = get_logger()

class BasePlatform(ABC):
    """Base class for all check-in platforms"""
    
    def __init__(self, name, config):
        self.name = name
        self.config = config
        self.logger = logger
        self.credentials = config.get('credentials', {})
        self.options = config.get('options', {})
    
    @abstractmethod
    def check_in(self):
        """
        Perform the check-in process
        
        Returns:
            dict: Result of check-in with keys:
                - success (bool): Whether check-in was successful
                - message (str): Additional information about the check-in
        """
        pass
    
    @abstractmethod
    def verify_status(self):
        """
        Verify if check-in was successful
        
        Returns:
            bool: True if check-in status is verified, False otherwise
        """
        pass
    
    def _handle_result(self, success, message=""):
        """
        Create a standardized result dictionary
        
        Args:
            success (bool): Whether the operation was successful
            message (str): Additional information
            
        Returns:
            dict: Standardized result
        """
        return {
            "success": success,
            "message": message,
            "platform": self.name,
            "timestamp": self._get_timestamp()
        }
    
    def _get_timestamp(self):
        """Get current timestamp"""
        import datetime
        return datetime.datetime.now().isoformat()
