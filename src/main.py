#!/usr/bin/env python3
import argparse
import sys
import time
import signal
import os
from src.checkin import CheckInManager
from src.scheduler import CheckInScheduler
from src.utils.logger import get_logger
from src.utils.config import load_config, save_config, get_default_config

logger = get_logger()

def signal_handler(sig, frame):
    """Handle interrupt signals"""
    logger.info("Received interrupt signal, shutting down...")
    if scheduler:
        scheduler.stop()
    sys.exit(0)

def run_once(platform_name=None, config_path=None):
    """Run check-in once for specified platform or all platforms"""
    manager = CheckInManager(config_path)
    
    if platform_name:
        logger.info(f"Running one-time check-in for platform: {platform_name}")
        result = manager.check_in(platform_name)
    else:
        logger.info("Running one-time check-in for all platforms")
        result = manager.check_in()
    
    return result

def run_scheduler(config_path=None):
    """Run the scheduler continuously"""
    global scheduler
    
    manager = CheckInManager(config_path)
    scheduler = CheckInScheduler(manager, config_path)
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        scheduler.start()
        logger.info("Scheduler started. Press Ctrl+C to exit.")
        
        # Keep the main thread alive
        while True:
            time.sleep(60)
            next_runs = scheduler.get_next_runs()
            if next_runs:
                logger.info(f"Next scheduled runs: {next_runs}")
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received, shutting down...")
    finally:
        if scheduler:
            scheduler.stop()

def create_default_config(config_path=None):
    """Create a default configuration file"""
    default_config = get_default_config()
    
    if save_config(default_config, config_path):
        logger.info(f"Default configuration created at {config_path}")
        return True
    else:
        logger.error("Failed to create default configuration")
        return False

def main():
    parser = argparse.ArgumentParser(description="Automatic Check-in System")
    
    # Command group
    command_group = parser.add_mutually_exclusive_group(required=True)
    command_group.add_argument('--run-once', action='store_true', help='Run check-in once and exit')
    command_group.add_argument('--scheduler', action='store_true', help='Run the scheduler continuously')
    command_group.add_argument('--create-config', action='store_true', help='Create default configuration file')
    
    # Other options
    parser.add_argument('--platform', help='Specify platform name for check-in (only with --run-once)')
    parser.add_argument('--config', help='Path to configuration file')
    
    args = parser.parse_args()
    
    if args.create_config:
        create_default_config(args.config)
    elif args.run_once:
        run_once(args.platform, args.config)
    elif args.scheduler:
        run_scheduler(args.config)

if __name__ == "__main__":
    main()
