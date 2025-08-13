import subprocess
import time
import os
from src.platforms.base import BasePlatform

class AppPlatform(BasePlatform):
    """Implementation for app-based check-in platforms using ADB for Android"""
    
    def __init__(self, name, config):
        super().__init__(name, config)
        self.package_name = config.get('package_name')
        self.activity_name = config.get('activity_name')
        self.adb_path = config.get('adb_path', 'adb')  # Default to system adb
        self.device_id = config.get('device_id')
        self.tap_coordinates = config.get('tap_coordinates', [])
        self.swipe_actions = config.get('swipe_actions', [])
    
    def check_in(self):
        """Perform app-based check-in using ADB"""
        if not self.package_name:
            return self._handle_result(False, "App package name not configured")
        
        try:
            # Check if device is connected
            if not self._verify_device_connected():
                return self._handle_result(False, "Device not connected or not authorized")
            
            # Launch the app
            if not self._launch_app():
                return self._handle_result(False, "Failed to launch app")
            
            # Wait for app to load
            time.sleep(self.options.get('app_load_delay', 5))
            
            # Perform tap actions
            for tap in self.tap_coordinates:
                if not self._tap_screen(tap.get('x'), tap.get('y'), tap.get('delay', 1)):
                    return self._handle_result(False, f"Failed to tap at coordinates {tap}")
            
            # Perform swipe actions
            for swipe in self.swipe_actions:
                if not self._swipe_screen(
                    swipe.get('start_x'), swipe.get('start_y'),
                    swipe.get('end_x'), swipe.get('end_y'),
                    swipe.get('duration', 300), swipe.get('delay', 1)
                ):
                    return self._handle_result(False, f"Failed to perform swipe {swipe}")
            
            # Verify check-in status
            if self.verify_status():
                return self._handle_result(True, "App check-in successful")
            else:
                return self._handle_result(False, "App check-in verification failed")
                
        except Exception as e:
            self.logger.error(f"Error during app check-in: {str(e)}")
            return self._handle_result(False, f"Error: {str(e)}")
    
    def _verify_device_connected(self):
        """Verify if the Android device is connected and authorized"""
        try:
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            adb_command.append('devices')
            
            result = subprocess.run(adb_command, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.logger.error(f"ADB command failed: {result.stderr}")
                return False
            
            # Check if the device is in the list and authorized
            device_list = result.stdout.strip().split('\n')[1:]
            
            if self.device_id:
                # Check for specific device
                for device in device_list:
                    if self.device_id in device and 'unauthorized' not in device:
                        return True
                return False
            else:
                # Check if any device is connected
                return len(device_list) > 0 and any('device' in line for line in device_list)
                
        except Exception as e:
            self.logger.error(f"Error checking device connection: {str(e)}")
            return False
    
    def _launch_app(self):
        """Launch the app using ADB"""
        try:
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            
            if self.activity_name:
                # Launch specific activity
                adb_command.extend(['shell', 'am', 'start', '-n', 
                                  f"{self.package_name}/{self.activity_name}"])
            else:
                # Launch app using package name
                adb_command.extend(['shell', 'monkey', '-p', self.package_name, '-c', 
                                  'android.intent.category.LAUNCHER', '1'])
            
            result = subprocess.run(adb_command, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.logger.error(f"Failed to launch app: {result.stderr}")
                return False
            
            self.logger.info(f"App launched: {self.package_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error launching app: {str(e)}")
            return False
    
    def _tap_screen(self, x, y, delay=1):
        """Perform a tap action at the specified coordinates"""
        try:
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            
            adb_command.extend(['shell', 'input', 'tap', str(x), str(y)])
            
            result = subprocess.run(adb_command, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.logger.error(f"Tap action failed: {result.stderr}")
                return False
            
            self.logger.info(f"Tapped at ({x}, {y})")
            time.sleep(delay)
            return True
            
        except Exception as e:
            self.logger.error(f"Error performing tap: {str(e)}")
            return False
    
    def _swipe_screen(self, start_x, start_y, end_x, end_y, duration=300, delay=1):
        """Perform a swipe action between the specified coordinates"""
        try:
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            
            adb_command.extend(['shell', 'input', 'swipe', 
                              str(start_x), str(start_y), 
                              str(end_x), str(end_y), 
                              str(duration)])
            
            result = subprocess.run(adb_command, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.logger.error(f"Swipe action failed: {result.stderr}")
                return False
            
            self.logger.info(f"Swiped from ({start_x}, {start_y}) to ({end_x}, {end_y})")
            time.sleep(delay)
            return True
            
        except Exception as e:
            self.logger.error(f"Error performing swipe: {str(e)}")
            return False
    
    def verify_status(self):
        """
        Verify if check-in was successful
        For app platforms, this could be implemented by:
        1. Taking a screenshot and analyzing it
        2. Checking for specific UI elements
        3. Checking app logs
        
        For simplicity, we'll assume success unless configured otherwise
        """
        verification_method = self.options.get('verification_method')
        
        if not verification_method:
            self.logger.warning("No verification method configured, assuming check-in was successful")
            return True
        
        if verification_method == 'screenshot':
            return self._verify_with_screenshot()
        elif verification_method == 'log':
            return self._verify_with_logs()
        else:
            self.logger.warning(f"Unknown verification method: {verification_method}")
            return True
    
    def _verify_with_screenshot(self):
        """Verify check-in by taking a screenshot and analyzing it"""
        # This is a simplified implementation
        # A real implementation would use image recognition to verify success
        try:
            screenshot_path = f"/tmp/checkin_{self.name}_{int(time.time())}.png"
            
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            
            adb_command.extend(['shell', 'screencap', '-p', '/sdcard/screenshot.png'])
            subprocess.run(adb_command, check=True)
            
            # Pull the screenshot to local machine
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            
            adb_command.extend(['pull', '/sdcard/screenshot.png', screenshot_path])
            subprocess.run(adb_command, check=True)
            
            self.logger.info(f"Screenshot saved to {screenshot_path}")
            
            # Here you would analyze the screenshot for success indicators
            # For now, we'll just assume success
            return True
            
        except Exception as e:
            self.logger.error(f"Error verifying with screenshot: {str(e)}")
            return False
    
    def _verify_with_logs(self):
        """Verify check-in by examining app logs"""
        try:
            adb_command = [self.adb_path]
            if self.device_id:
                adb_command.extend(['-s', self.device_id])
            
            adb_command.extend(['logcat', '-d', '-s', self.package_name])
            
            result = subprocess.run(adb_command, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.logger.error(f"Failed to get logs: {result.stderr}")
                return False
            
            # Search for success indicators in logs
            success_indicators = self.options.get('log_success_indicators', [])
            if not success_indicators:
                return True
            
            for indicator in success_indicators:
                if indicator in result.stdout:
                    self.logger.info(f"Found success indicator in logs: {indicator}")
                    return True
            
            self.logger.warning("No success indicators found in logs")
            return False
            
        except Exception as e:
            self.logger.error(f"Error verifying with logs: {str(e)}")
            return False
