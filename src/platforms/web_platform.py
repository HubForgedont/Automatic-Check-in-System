import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from src.platforms.base import BasePlatform

class WebPlatform(BasePlatform):
    """Implementation for web-based check-in platforms"""
    
    def __init__(self, name, config):
        super().__init__(name, config)
        self.url = config.get('url')
        self.selectors = config.get('selectors', {})
        self.driver = None
    
    def _initialize_driver(self):
        """Initialize the web driver with appropriate options"""
        chrome_options = Options()
        
        # Apply options from config
        if self.options.get('headless', True):
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        if self.options.get('user_agent'):
            chrome_options.add_argument(f'user-agent={self.options.get("user_agent")}')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_window_size(1366, 768)
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize web driver: {str(e)}")
            return False
    
    def check_in(self):
        """Perform web-based check-in"""
        if not self.url:
            return self._handle_result(False, "URL not configured")
        
        try:
            # Initialize the driver
            if not self._initialize_driver():
                return self._handle_result(False, "Failed to initialize web driver")
            
            # Navigate to the website
            self.logger.info(f"Navigating to {self.url}")
            self.driver.get(self.url)
            
            # Wait for page to load
            time.sleep(self.options.get('page_load_delay', 3))
            
            # Login if credentials are provided
            if self.credentials and self.selectors.get('login'):
                self._perform_login()
            
            # Find and click the check-in button
            if self._click_checkin_button():
                # Verify the check-in was successful
                if self.verify_status():
                    return self._handle_result(True, "Check-in successful")
                else:
                    return self._handle_result(False, "Check-in verification failed")
            else:
                return self._handle_result(False, "Failed to find or click check-in button")
                
        except Exception as e:
            self.logger.error(f"Error during web check-in: {str(e)}")
            return self._handle_result(False, f"Error: {str(e)}")
        finally:
            if self.driver:
                self.driver.quit()
    
    def _perform_login(self):
        """Handle the login process"""
        login_selectors = self.selectors.get('login', {})
        
        try:
            # Find and fill username field
            if login_selectors.get('username_field'):
                username_field = self.driver.find_element(By.CSS_SELECTOR, login_selectors.get('username_field'))
                username_field.clear()
                username_field.send_keys(self.credentials.get('username', ''))
                time.sleep(random.uniform(0.5, 1.5))
            
            # Find and fill password field
            if login_selectors.get('password_field'):
                password_field = self.driver.find_element(By.CSS_SELECTOR, login_selectors.get('password_field'))
                password_field.clear()
                password_field.send_keys(self.credentials.get('password', ''))
                time.sleep(random.uniform(0.5, 1.5))
            
            # Click login button
            if login_selectors.get('submit_button'):
                login_button = self.driver.find_element(By.CSS_SELECTOR, login_selectors.get('submit_button'))
                login_button.click()
                
                # Wait for login to complete
                time.sleep(self.options.get('login_delay', 5))
                
                self.logger.info("Login completed")
                return True
            
        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            return False
    
    def _click_checkin_button(self):
        """Find and click the check-in button"""
        checkin_selector = self.selectors.get('checkin_button')
        if not checkin_selector:
            self.logger.error("Check-in button selector not configured")
            return False
        
        try:
            # Wait for the check-in button to be clickable
            wait = WebDriverWait(self.driver, self.options.get('element_timeout', 10))
            checkin_button = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, checkin_selector))
            )
            
            # Add a small random delay to simulate human behavior
            time.sleep(random.uniform(1.0, 2.0))
            
            # Click the button
            checkin_button.click()
            
            # Wait for any animations or responses
            time.sleep(self.options.get('action_delay', 3))
            
            self.logger.info("Check-in button clicked")
            return True
            
        except TimeoutException:
            self.logger.error(f"Check-in button not found or not clickable: {checkin_selector}")
            return False
        except Exception as e:
            self.logger.error(f"Error clicking check-in button: {str(e)}")
            return False
    
    def verify_status(self):
        """Verify if check-in was successful by looking for success indicators"""
        success_indicator = self.selectors.get('success_indicator')
        if not success_indicator:
            self.logger.warning("Success indicator not configured, assuming check-in was successful")
            return True
        
        try:
            # Wait for the success indicator to appear
            wait = WebDriverWait(self.driver, self.options.get('verification_timeout', 10))
            success_element = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, success_indicator))
            )
            
            self.logger.info(f"Success indicator found: {success_element.text}")
            return True
            
        except TimeoutException:
            self.logger.error(f"Success indicator not found: {success_indicator}")
            return False
        except Exception as e:
            self.logger.error(f"Error verifying check-in status: {str(e)}")
            return False
