import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.sebi_scraper import SEBIScraper
from app.services.chittorgarh_scraper import ChittorgarhScraper
from app.services.data_merger import DataMerger
from app.services.notification_service import NotificationService
from app.services.azure_openai import AzureOpenAIService
from app.core.database import AsyncSessionLocal, IPO, AuditReport, RHPFile
from app.models.ipo import NotificationData, ScrapingError
from sqlalchemy import select
import json
from typing import List
from datetime import datetime

scheduler = AsyncIOScheduler()
sebi_scraper = SEBIScraper()
chittorgarh_scraper = ChittorgarhScraper()
data_merger = DataMerger()
notification_service = NotificationService()
ai_service = AzureOpenAIService()

async def update_ipo_statuses():
    """Update IPO statuses based on current date and remove old closed IPOs"""
    try:
        from datetime import date, datetime, timedelta
        today = date.today()
        
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(IPO))
            ipos = result.scalars().all()
            
            updated_count = 0
            removed_count = 0
            
            for ipo in ipos:
                # Parse dates from timeline or date fields
                open_date = None
                close_date = None
                
                try:
                    # Try parsing from timeline (e.g., "3-5 Dec" or "02-Dec-2024 - 04-Dec-2024")
                    if ipo.timeline:
                        try:
                            if ' - ' in ipo.timeline:
                                parts = ipo.timeline.split(' - ')
                                open_date = datetime.strptime(parts[0].strip(), "%d-%b-%Y").date()
                                close_date = datetime.strptime(parts[1].strip(), "%d-%b-%Y").date()
                            elif '-' in ipo.timeline and ' ' in ipo.timeline:
                                parts = ipo.timeline.split()
                                if len(parts) == 2:
                                    dates = parts[0].split('-')
                                    month = parts[1]
                                    current_year = today.year
                                    open_date = datetime.strptime(f"{dates[0]}-{month}-{current_year}", "%d-%b-%Y").date()
                                    close_date = datetime.strptime(f"{dates[1]}-{month}-{current_year}", "%d-%b-%Y").date()
                        except:
                            pass
                    
                    # Fallback to date fields if available
                    if not open_date and ipo.open_date:
                        if isinstance(ipo.open_date, date):
                            open_date = ipo.open_date
                    
                    if not close_date and ipo.close_date:
                        if isinstance(ipo.close_date, date):
                            close_date = ipo.close_date
                    
                    # Update status based on dates
                    if open_date and close_date:
                        old_status = ipo.status
                        
                        if open_date <= today <= close_date:
                            ipo.status = "Live"
                        elif today > close_date:
                            ipo.status = "Closed"
                            
                            # Remove IPOs closed more than 30 days ago
                            if today > close_date + timedelta(days=30):
                                await db.delete(ipo)
                                removed_count += 1
                                print(f"Removed old IPO: {ipo.company_name}")
                                continue
                        elif today < open_date:
                            ipo.status = "Upcoming"
                        
                        if old_status != ipo.status:
                            updated_count += 1
                            print(f"Updated {ipo.company_name}: {old_status} → {ipo.status}")
                
                except Exception as e:
                    print(f"Error parsing dates for {ipo.company_name}: {e}")
                    continue
            
            await db.commit()
            print(f"Status update complete: {updated_count} updated, {removed_count} removed")
            
    except Exception as e:
        print(f"Error updating IPO statuses: {e}")

async def fetch_and_analyze_ipos():
    """Fetch IPO data from SEBI and Chittorgarh, merge, and analyze with AI"""
    all_errors: List[ScrapingError] = []
    successful_downloads = 0
    failed_downloads = 0
    data_mismatches = []
    
    try:
        # Update statuses first
        await update_ipo_statuses()
        
        # Clear previous errors
        sebi_scraper.clear_errors()
        chittorgarh_scraper.clear_errors()
        
        print("Starting IPO data collection...")
        
        # Fetch data only from Chittorgarh (ipowatch)
        # SEBI scraper disabled - not updating database
        print("Fetching IPO data from ipowatch...")
        chittorgarh_ipos = await chittorgarh_scraper.fetch_ipo_data()
        all_errors.extend(chittorgarh_scraper.get_errors())
        
        # Use only Chittorgarh data (SEBI disabled)
        merged_ipos = chittorgarh_ipos
        
        # Collect data mismatches
        for ipo in merged_ipos:
            if ipo.data_mismatches:
                for mismatch in ipo.data_mismatches:
                    data_mismatches.append(f"{ipo.company_name}: {mismatch}")
        
        async with AsyncSessionLocal() as db:
            for ipo in merged_ipos:
                # Check if IPO already exists
                result = await db.execute(select(IPO).where(IPO.company_name == ipo.company_name))
                existing = result.scalar_one_or_none()
                
                if existing:
                    # Update existing IPO and recalculate dates/status
                    from datetime import datetime, date
                    existing.issue_size = ipo.issue_size
                    existing.price_band = ipo.price_band
                    existing.timeline = ipo.timeline
                    existing.gmp = ipo.chittorgarh_data.get('gmp', 'TBD') if ipo.chittorgarh_data else 'TBD'
                    existing.listing_gain = ipo.chittorgarh_data.get('listing_gain', 'TBD') if ipo.chittorgarh_data else 'TBD'
                    existing.financials = json.dumps(ipo.financials) if ipo.financials else None
                    existing.gmp_history = json.dumps(ipo.gmp_history) if ipo.gmp_history else None
                    
                    # Update dates and status from timeline
                    today = date.today()
                    current_year = today.year
                    
                    if ipo.timeline:
                        try:
                            if ' - ' in ipo.timeline:
                                parts = ipo.timeline.split(' - ')
                                existing.open_date = datetime.strptime(parts[0].strip(), "%d-%b-%Y").date()
                                existing.close_date = datetime.strptime(parts[1].strip(), "%d-%b-%Y").date()
                            elif '-' in ipo.timeline and ' ' in ipo.timeline:
                                parts = ipo.timeline.split()
                                if len(parts) == 2:
                                    dates = parts[0].split('-')
                                    month = parts[1]
                                    existing.open_date = datetime.strptime(f"{dates[0]}-{month}-{current_year}", "%d-%b-%Y").date()
                                    existing.close_date = datetime.strptime(f"{dates[1]}-{month}-{current_year}", "%d-%b-%Y").date()
                            
                            if existing.open_date and existing.close_date:
                                if existing.open_date <= today <= existing.close_date:
                                    existing.status = "Live"
                                elif today > existing.close_date:
                                    existing.status = "Closed"
                                else:
                                    existing.status = "Upcoming"
                        except Exception as e:
                            print(f"Date update error for {ipo.company_name}: {e}")
                    
                    print(f"Updated {ipo.company_name}: {existing.status}")
                else:
                    # Insert new IPO with all fields
                    from datetime import datetime, date
                    open_date = None
                    close_date = None
                    initial_status = "Upcoming"
                    today = date.today()
                    current_year = today.year
                    
                    # Parse timeline like "3-5 Dec" or "02-Dec-2024 - 04-Dec-2024"
                    if ipo.timeline:
                        try:
                            if ' - ' in ipo.timeline:
                                # Format: "02-Dec-2024 - 04-Dec-2024"
                                parts = ipo.timeline.split(' - ')
                                open_date = datetime.strptime(parts[0].strip(), "%d-%b-%Y").date()
                                close_date = datetime.strptime(parts[1].strip(), "%d-%b-%Y").date()
                            elif '-' in ipo.timeline and ' ' in ipo.timeline:
                                # Format: "3-5 Dec" or "10-12 Dec"
                                parts = ipo.timeline.split()
                                if len(parts) == 2:
                                    dates = parts[0].split('-')
                                    month = parts[1]
                                    open_date = datetime.strptime(f"{dates[0]}-{month}-{current_year}", "%d-%b-%Y").date()
                                    close_date = datetime.strptime(f"{dates[1]}-{month}-{current_year}", "%d-%b-%Y").date()
                            
                            # Determine status based on dates
                            if open_date and close_date:
                                if open_date <= today <= close_date:
                                    initial_status = "Live"
                                elif today > close_date:
                                    initial_status = "Closed"
                                else:
                                    initial_status = "Upcoming"
                        except Exception as e:
                            print(f"Date parse error for {ipo.company_name}: {e}")
                    
                    db_ipo = IPO(
                        company_name=ipo.company_name,
                        company_url=ipo.chittorgarh_data.get('company_url') if ipo.chittorgarh_data else None,
                        issue_size=ipo.issue_size,
                        retail_quota=ipo.chittorgarh_data.get('retail_quota', '10%'),
                        price_band=ipo.price_band,
                        timeline=ipo.timeline,
                        open_date=open_date,
                        close_date=close_date,
                        status=initial_status,
                        ipo_type="Mainboard",
                        gmp=ipo.chittorgarh_data.get('gmp', 'TBD') if ipo.chittorgarh_data else 'TBD',
                        listing_gain=ipo.chittorgarh_data.get('listing_gain', 'TBD') if ipo.chittorgarh_data else 'TBD',
                        financials=json.dumps(ipo.financials) if ipo.financials else None,
                        gmp_history=json.dumps(ipo.gmp_history) if ipo.gmp_history else None,
                        document_url=ipo.document_url
                    )
                    db.add(db_ipo)
                    print(f"Added {ipo.company_name}: {initial_status} (Open: {open_date}, Close: {close_date})")
                    
                    # If document URL available, analyze it
                    if ipo.document_url:
                        try:
                            doc_content = await sebi_scraper.download_prospectus(
                                ipo.company_name, ipo.document_url
                            )
                            analysis = await ai_service.analyze_prospectus(
                                ipo.company_name, doc_content.decode('utf-8', errors='ignore')
                            )
                            
                            db_report = AuditReport(
                                company_name=analysis.company_name,
                                risk_score=analysis.risk_score,
                                confidence=analysis.confidence,
                                summary=analysis.summary,
                                pros=json.dumps(analysis.pros),
                                cons=json.dumps(analysis.cons)
                            )
                            db.add(db_report)
                            successful_downloads += 1
                        except Exception as e:
                            failed_downloads += 1
                            error = ScrapingError(
                                source="analysis",
                                error_type="document_analysis_error",
                                error_message=f"Error analyzing document: {str(e)}",
                                company_name=ipo.company_name,
                                file_url=ipo.document_url
                            )
                            all_errors.append(error)
                            print(f"Error analyzing document for {ipo.company_name}: {e}")
            
            await db.commit()
            print(f"Processed {len(merged_ipos)} IPOs from ipowatch")
        
        # Send notification about errors and mismatches
        if all_errors or data_mismatches:
            notification_data = NotificationData(
                errors=all_errors,
                successful_downloads=successful_downloads,
                failed_downloads=failed_downloads,
                data_mismatches=data_mismatches
            )
            
            # Log errors to file
            try:
                await notification_service.log_errors(notification_data)
            except Exception as e:
                print(f"Failed to log errors to file: {e}")
            
            # Always log to console as fallback
            notification_service.log_console_notification(notification_data)
        else:
            print("No errors or mismatches detected in this run.")
                    
    except Exception as e:
        error = ScrapingError(
            source="scheduler",
            error_type="general_error",
            error_message=f"Error in scheduled task: {str(e)}"
        )
        all_errors.append(error)
        
        # Log error notification
        notification_data = NotificationData(
            errors=all_errors,
            successful_downloads=successful_downloads,
            failed_downloads=failed_downloads,
            data_mismatches=data_mismatches
        )
        notification_service.log_console_notification(notification_data)
        try:
            await notification_service.log_errors(notification_data)
        except Exception as e:
            print(f"Failed to log errors to file: {e}")
        print(f"Error in scheduled task: {e}")

def start_scheduler():
    # Run immediately on startup
    scheduler.add_job(fetch_and_analyze_ipos, 'date')
    # Then fetch data every 12 hours
    scheduler.add_job(fetch_and_analyze_ipos, 'interval', hours=12)
    # Update statuses every 24 hours
    scheduler.add_job(update_ipo_statuses, 'interval', hours=24)
    scheduler.start()
    print("Scheduler started - scraping now, then every 12h. Status update every 24h")

async def run_manual_scraping():
    """Manual trigger for testing"""
    from datetime import datetime
    
    start_time = datetime.now()
    processed_count = 0
    new_ipos_count = 0
    errors = []
    
    try:
        # Get initial count
        async with AsyncSessionLocal() as db:
            initial_result = await db.execute(select(IPO))
            initial_count = len(initial_result.scalars().all())
        
        await fetch_and_analyze_ipos()
        
        # Get final count
        async with AsyncSessionLocal() as db:
            final_result = await db.execute(select(IPO))
            final_count = len(final_result.scalars().all())
            new_ipos_count = final_count - initial_count
            processed_count = final_count
        
        return {
            "timestamp": start_time.isoformat(),
            "processed_ipos": processed_count,
            "new_ipos": new_ipos_count,
            "errors": errors,
            "status": "success"
        }
    except Exception as e:
        errors.append(str(e))
        return {
            "timestamp": start_time.isoformat(),
            "processed_ipos": processed_count,
            "new_ipos": new_ipos_count,
            "errors": errors,
            "status": "error"
        }