#!/usr/bin/env python3
"""
Test script for the enhanced IPO scraping system
"""
import asyncio
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.sebi_scraper import SEBIScraper
from app.services.chittorgarh_scraper import ChittorgarhScraper
from app.services.data_merger import DataMerger
from app.services.notification_service import NotificationService
from app.models.ipo import NotificationData

async def test_scrapers():
    """Test both scrapers individually"""
    print("="*60)
    print("TESTING INDIVIDUAL SCRAPERS")
    print("="*60)
    
    # Test SEBI scraper
    print("\n1. Testing SEBI Scraper...")
    sebi_scraper = SEBIScraper()
    sebi_ipos = await sebi_scraper.fetch_ipo_data()
    sebi_errors = sebi_scraper.get_errors()
    
    print(f"   SEBI IPOs found: {len(sebi_ipos)}")
    print(f"   SEBI errors: {len(sebi_errors)}")
    
    if sebi_ipos:
        print("   Sample SEBI IPO:")
        sample = sebi_ipos[0]
        print(f"     Company: {sample.company_name}")
        print(f"     Timeline: {sample.timeline}")
        print(f"     Status: {sample.status}")
        print(f"     Data Source: {sample.data_source}")
    
    # Test Chittorgarh scraper
    print("\n2. Testing Chittorgarh Scraper...")
    chittorgarh_scraper = ChittorgarhScraper()
    chittorgarh_ipos = await chittorgarh_scraper.fetch_ipo_data()
    chittorgarh_errors = chittorgarh_scraper.get_errors()
    
    print(f"   Chittorgarh IPOs found: {len(chittorgarh_ipos)}")
    print(f"   Chittorgarh errors: {len(chittorgarh_errors)}")
    
    if chittorgarh_ipos:
        print("   Sample Chittorgarh IPO:")
        sample = chittorgarh_ipos[0]
        print(f"     Company: {sample.company_name}")
        print(f"     Timeline: {sample.timeline}")
        print(f"     Open Date: {sample.open_date}")
        print(f"     Close Date: {sample.close_date}")
        print(f"     Lot Size: {sample.lot_size}")
        print(f"     Data Source: {sample.data_source}")
    
    return sebi_ipos, chittorgarh_ipos, sebi_errors + chittorgarh_errors

async def test_data_merger(sebi_ipos, chittorgarh_ipos):
    """Test data merging functionality"""
    print("\n" + "="*60)
    print("TESTING DATA MERGER")
    print("="*60)
    
    merger = DataMerger()
    merged_ipos = merger.merge_ipo_data(sebi_ipos, chittorgarh_ipos)
    
    print(f"Total merged IPOs: {len(merged_ipos)}")
    
    # Count by data source
    sebi_count = len([ipo for ipo in merged_ipos if ipo.data_source.value == "sebi"])
    chittorgarh_count = len([ipo for ipo in merged_ipos if ipo.data_source.value == "chittorgarh"])
    merged_count = len([ipo for ipo in merged_ipos if ipo.data_source.value == "merged"])
    
    print(f"SEBI only: {sebi_count}")
    print(f"Chittorgarh only: {chittorgarh_count}")
    print(f"Merged: {merged_count}")
    
    # Show mismatches
    mismatches = []\n    for ipo in merged_ipos:\n        if ipo.data_mismatches:\n            for mismatch in ipo.data_mismatches:\n                mismatches.append(f"{ipo.company_name}: {mismatch}")\n    \n    print(f"Data mismatches found: {len(mismatches)}")
    if mismatches:
        print("Sample mismatches:")
        for mismatch in mismatches[:3]:  # Show first 3
            print(f"  - {mismatch}")
    
    return merged_ipos, mismatches

async def test_notifications(errors, mismatches):
    """Test notification system"""
    print("\n" + "="*60)
    print("TESTING NOTIFICATION SYSTEM")
    print("="*60)
    
    notification_service = NotificationService()
    
    notification_data = NotificationData(
        errors=errors,
        successful_downloads=5,
        failed_downloads=len([e for e in errors if "download" in e.error_type]),
        data_mismatches=mismatches
    )
    
    # Test console notification (always works)
    print("Testing console notification:")
    notification_service.log_console_notification(notification_data)
    
    # Test email notification (may fail if not configured)
    print("\nTesting email notification...")
    try:
        await notification_service.send_error_notification(notification_data)
        print("Email notification sent successfully!")
    except Exception as e:
        print(f"Email notification failed (expected if not configured): {e}")

async def main():
    """Main test function"""
    print("Starting FinGuard IPO Scraping System Test")
    print("This test will check all components without saving to database")
    
    try:
        # Test scrapers
        sebi_ipos, chittorgarh_ipos, all_errors = await test_scrapers()
        
        # Test data merger
        merged_ipos, mismatches = await test_data_merger(sebi_ipos, chittorgarh_ipos)
        
        # Test notifications
        await test_notifications(all_errors, mismatches)
        
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"SEBI IPOs: {len(sebi_ipos)}")
        print(f"Chittorgarh IPOs: {len(chittorgarh_ipos)}")
        print(f"Merged IPOs: {len(merged_ipos)}")
        print(f"Total Errors: {len(all_errors)}")
        print(f"Data Mismatches: {len(mismatches)}")
        print("\nTest completed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())