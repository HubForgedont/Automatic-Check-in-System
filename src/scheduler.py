import schedule
import time
import random
import threading
from datetime import datetime, timedelta
from src.utils.logger import get_logger
from src.utils.config import load_config

logger = get_logger()

class CheckInScheduler:
    def __init__(self, checkin_manager, config_path=None):
        self.checkin_manager = checkin_manager
        self.config = load_config(config_path)
        self.running = False
        self.thread = None

    def _random_time_within_range(self, start_time_str, end_time_str):
        """Generate a random time within the specified range"""
        format_str = "%H:%M"
        start_time = datetime.strptime(start_time_str, format_str)
        end_time = datetime.strptime(end_time_str, format_str)
        
        if end_time < start_time:  # Handle overnight ranges
            end_time += timedelta(days=1)
        
        time_delta = (end_time - start_time).total_seconds()
        random_seconds = random.randint(0, int(time_delta))
        random_time = start_time + timedelta(seconds=random_seconds)
        
        return random_time.strftime(format_str)

    def _schedule_platform(self, platform_name, platform_config):
        """Schedule check-ins for a specific platform"""
        schedule_type = platform_config.get('schedule_type', 'daily')
        
        if schedule_type == 'daily':
            time_range = platform_config.get('time_range', {})
            start_time = time_range.get('start', '09:00')
            end_time = time_range.get('end', '10:00')
            
            # Generate a random time within the range
            checkin_time = self._random_time_within_range(start_time, end_time)
            
            logger.info(f"Scheduling {platform_name} for daily check-in at {checkin_time}")
            schedule.every().day.at(checkin_time).do(
                self.checkin_manager.check_in, platform_name=platform_name
            )
            
        elif schedule_type == 'interval':
            interval_hours = platform_config.get('interval_hours', 24)
            logger.info(f"Scheduling {platform_name} for check-in every {interval_hours} hours")
            schedule.every(interval_hours).hours.do(
                self.checkin_manager.check_in, platform_name=platform_name
            )
            
        elif schedule_type == 'weekday':
            days = platform_config.get('days', ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'])
            checkin_time = platform_config.get('time', '09:00')
            
            for day in days:
                logger.info(f"Scheduling {platform_name} for check-in every {day} at {checkin_time}")
                getattr(schedule.every(), day).at(checkin_time).do(
                    self.checkin_manager.check_in, platform_name=platform_name
                )
        else:
            logger.warning(f"Unknown schedule type: {schedule_type} for {platform_name}")

    def setup_schedules(self):
        """Set up all check-in schedules based on configuration"""
        # Clear any existing schedules
        schedule.clear()
        
        for platform_name, platform_config in self.config.get('platforms', {}).items():
            self._schedule_platform(platform_name, platform_config)
        
        # Add a daily schedule randomization
        schedule.every().day.at("00:01").do(self.setup_schedules)
        
        logger.info("All check-in schedules have been set up")

    def start(self):
        """Start the scheduler in a separate thread"""
        if self.running:
            logger.warning("Scheduler is already running")
            return
        
        self.running = True
        self.setup_schedules()
        
        def run_scheduler():
            logger.info("Starting scheduler thread")
            while self.running:
                schedule.run_pending()
                time.sleep(1)
            logger.info("Scheduler thread stopped")
        
        self.thread = threading.Thread(target=run_scheduler)
        self.thread.daemon = True
        self.thread.start()
        
        logger.info("Scheduler started successfully")

    def stop(self):
        """Stop the scheduler thread"""
        if not self.running:
            logger.warning("Scheduler is not running")
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        logger.info("Scheduler stopped")

    def get_next_runs(self):
        """Get information about the next scheduled runs"""
        next_runs = []
        for job in schedule.jobs:
            next_runs.append({
                'job': str(job),
                'next_run': job.next_run
            })
        return next_runs
