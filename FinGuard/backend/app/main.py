from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.core.database import init_db
from app.services.scheduler import start_scheduler

app = FastAPI(title="FinGuard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    await init_db()
    start_scheduler()

@app.get("/")
async def root():
    return {"message": "FinGuard API is running"}

@app.get("/scrape-sebi")
async def scrape_sebi_now():
    """Manual endpoint to scrape SEBI data immediately"""
    from app.services.sebi_scraper import SEBIScraper
    from app.core.database import AsyncSessionLocal, IPO
    from sqlalchemy import select
    
    scraper = SEBIScraper()
    scraped_ipos = await scraper.fetch_ipo_data()
    
    # Get current database count
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(IPO))
        existing_ipos = result.scalars().all()
        
        # Add new IPOs
        new_count = 0
        for ipo in scraped_ipos:
            existing = await db.execute(select(IPO).where(IPO.company_name == ipo.company_name))
            if not existing.scalar_one_or_none():
                db_ipo = IPO(
                    company_name=ipo.company_name,
                    issue_size=ipo.issue_size,
                    price_band=ipo.price_band,
                    timeline=ipo.timeline,
                    status=ipo.status,
                    document_url=ipo.document_url
                )
                db.add(db_ipo)
                new_count += 1
                print(f"Adding to database: {ipo.company_name}")
        
        await db.commit()
        print(f"Database updated: {new_count} new IPOs added")
    
    return {
        "message": "SEBI scraping completed",
        "scraped_from_sebi": len(scraped_ipos),
        "new_ipos_added": new_count,
        "total_in_database": len(existing_ipos) + new_count,
        "debug_info": "Check console logs and sebi_response.html file for details",
        "scraped_data": [{
            "company_name": ipo.company_name,
            "issue_size": ipo.issue_size,
            "price_band": ipo.price_band,
            "timeline": ipo.timeline,
            "status": ipo.status
        } for ipo in scraped_ipos]
    }