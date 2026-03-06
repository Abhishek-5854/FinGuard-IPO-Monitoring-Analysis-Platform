from typing import List
from app.models.ipo import ScrapingError, NotificationData
from app.services.file_logger import FileLogger
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        self.file_logger = FileLogger()
    
    async def log_errors(self, notification_data: NotificationData):
        """Log errors to file"""
        try:
            self.file_logger.log_errors(notification_data)
            logger.info("Errors logged to file successfully")
        except Exception as e:
            logger.error(f"Failed to log errors to file: {e}")
    

    
    def log_console_notification(self, notification_data: NotificationData):
        """Log notification to console as fallback"""
        print(f"\n{'='*50}")
        print(f"FINGUARD SCRAPING REPORT - {notification_data.timestamp}")
        print(f"{'='*50}")
        print(f"Successful Downloads: {notification_data.successful_downloads}")
        print(f"Failed Downloads: {notification_data.failed_downloads}")
        print(f"Data Mismatches: {len(notification_data.data_mismatches)}")
        print(f"Total Errors: {len(notification_data.errors)}")
        
        if notification_data.errors:
            print(f"\nERRORS:")
            for error in notification_data.errors:
                print(f"  [{error.source.upper()}] {error.error_type}: {error.error_message}")
                if error.company_name:
                    print(f"    Company: {error.company_name}")
                if error.file_url:
                    print(f"    File: {error.file_url}")
        
        if notification_data.data_mismatches:
            print(f"\nDATA MISMATCHES:")
            for mismatch in notification_data.data_mismatches:
                print(f"  {mismatch}")
        
        print(f"{'='*50}\n")
        
        # Also log to file
        self.file_logger.log_errors(notification_data)