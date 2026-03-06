import json
import os
from datetime import datetime
from typing import List
from app.models.ipo import ScrapingError, NotificationData

class FileLogger:
    def __init__(self, log_file: str = "scraping_errors.json"):
        self.log_file = os.path.join("backend", log_file)
        
    def log_errors(self, notification_data: NotificationData):
        """Log errors to JSON file"""
        log_entry = {
            "timestamp": notification_data.timestamp.isoformat(),
            "summary": {
                "successful_downloads": notification_data.successful_downloads,
                "failed_downloads": notification_data.failed_downloads,
                "total_errors": len(notification_data.errors),
                "data_mismatches": len(notification_data.data_mismatches)
            },
            "errors": [
                {
                    "source": error.source,
                    "error_type": error.error_type,
                    "error_message": error.error_message,
                    "company_name": error.company_name,
                    "file_url": error.file_url,
                    "timestamp": error.timestamp.isoformat()
                }
                for error in notification_data.errors
            ],
            "data_mismatches": notification_data.data_mismatches
        }
        
        # Read existing logs
        logs = []
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            except:
                logs = []
        
        # Add new entry
        logs.append(log_entry)
        
        # Keep only last 50 entries
        logs = logs[-50:]
        
        # Write back to file
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
        
        print(f"Errors logged to {self.log_file}")