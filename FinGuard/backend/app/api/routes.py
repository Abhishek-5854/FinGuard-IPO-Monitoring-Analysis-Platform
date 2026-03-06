from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.core.database import get_db, IPO, AuditReport
from app.services.azure_openai import AzureOpenAIService
from datetime import datetime
import tempfile
from app.services.scheduler import run_manual_scraping, update_ipo_statuses
from app.models.ipo import IPODocument, AuditReport as AuditReportModel
from typing import List
import json
import os

router = APIRouter()
ai_service = AzureOpenAIService()

# In-memory conversation history (session_id -> messages)
conversation_history = {}

@router.get("/ipos", response_model=List[IPODocument])
async def get_ipos(db: Session = Depends(get_db)):
    result = await db.execute(select(IPO))
    ipos = result.scalars().all()
    return [IPODocument(
        company_name=ipo.company_name,
        issue_size=ipo.issue_size,
        price_band=ipo.price_band,
        timeline=ipo.timeline,
        status=ipo.status,
        document_url=ipo.document_url,
        risk_score=ipo.risk_score,
        ai_analysis=ipo.ai_analysis,
        open_date=ipo.open_date,
        close_date=ipo.close_date,
        lot_size=ipo.retail_quota,
        gmp=ipo.gmp,
        financials=json.loads(ipo.financials) if ipo.financials else None,
        gmp_history=json.loads(ipo.gmp_history) if ipo.gmp_history else None
    ) for ipo in ipos]

@router.post("/add-ipo")
async def add_ipo(ipo_data: dict, db: Session = Depends(get_db)):
    """Add single IPO to database"""
    try:
        # Check if IPO already exists
        existing = await db.execute(select(IPO).where(IPO.company_name == ipo_data["company_name"]))
        if existing.scalar_one_or_none():
            return {"message": "IPO already exists", "company": ipo_data["company_name"]}
        
        # Add new IPO
        db_ipo = IPO(
            company_name=ipo_data["company_name"],
            issue_size=ipo_data.get("issue_size", ""),
            price_band=ipo_data.get("price_band", ""),
            timeline=ipo_data.get("timeline", ""),
            status=ipo_data.get("status", "Upcoming")
        )
        db.add(db_ipo)
        await db.commit()
        
        return {"message": "IPO added successfully", "company": ipo_data["company_name"]}
    except Exception as e:
        return {"error": str(e)}

@router.post("/bulk-add-ipos")
async def bulk_add_ipos(ipos_list: List[dict], db: Session = Depends(get_db)):
    """Add multiple IPOs to database"""
    try:
        added_count = 0
        skipped_count = 0
        
        for ipo_data in ipos_list:
            # Check if IPO already exists
            existing = await db.execute(select(IPO).where(IPO.company_name == ipo_data["company_name"]))
            if existing.scalar_one_or_none():
                skipped_count += 1
                continue
            
            # Add new IPO
            db_ipo = IPO(
                company_name=ipo_data["company_name"],
                issue_size=ipo_data.get("issue_size", ""),
                price_band=ipo_data.get("price_band", ""),
                timeline=ipo_data.get("timeline", ""),
                status=ipo_data.get("status", "Upcoming")
            )
            db.add(db_ipo)
            added_count += 1
        
        await db.commit()
        
        return {
            "message": "Bulk IPO addition completed",
            "added": added_count,
            "skipped": skipped_count,
            "total_processed": len(ipos_list)
        }
    except Exception as e:
        return {"error": str(e)}

@router.get("/audit-reports", response_model=List[AuditReportModel])
async def get_audit_reports(db: Session = Depends(get_db)):
    result = await db.execute(select(AuditReport))
    reports = result.scalars().all()
    return [AuditReportModel(
        company_name=report.company_name,
        risk_score=report.risk_score,
        confidence=report.confidence,
        summary=report.summary,
        pros=json.loads(report.pros) if report.pros else [],
        cons=json.loads(report.cons) if report.cons else []
    ) for report in reports]

@router.get("/audit-reports/{company_name}", response_model=AuditReportModel)
async def get_audit_report(company_name: str, db: Session = Depends(get_db)):
    result = await db.execute(select(AuditReport).where(AuditReport.company_name == company_name))
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return AuditReportModel(
        company_name=report.company_name,
        risk_score=report.risk_score,
        confidence=report.confidence,
        summary=report.summary,
        pros=json.loads(report.pros) if report.pros else [],
        cons=json.loads(report.cons) if report.cons else []
    )

@router.post("/upload-prospectus")
async def upload_prospectus(file: UploadFile = File(...), company_name: str = "", db: Session = Depends(get_db)):
    if not file.filename.endswith(('.pdf', '.doc', '.docx')):
        raise HTTPException(status_code=400, detail="Invalid file format")
    
    try:
        # Save to downloads folder permanently
        downloads_dir = "downloads"
        os.makedirs(downloads_dir, exist_ok=True)
        
        content = await file.read()
        file_path = os.path.join(downloads_dir, file.filename)
        
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Extract company name if not provided
        if not company_name:
            company_name = file.filename.replace('.pdf', '').replace('-', ' ').replace('_', ' ')
        
        # Trigger background processing immediately
        if file.filename.endswith('.pdf'):
            import asyncio
            asyncio.create_task(ai_service.rag_service.process_pdf(company_name, file_path))
            print(f"[UPLOAD] Background processing started for {company_name}")
        
        return {
            "message": "File uploaded, processing started",
            "company_name": company_name,
            "status": "processing"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/dashboard-stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    try:
        # Count total IPOs
        total_result = await db.execute(select(func.count(IPO.id)))
        total_ipos = total_result.scalar()
        
        # Count high risk reports
        high_risk_result = await db.execute(select(func.count(AuditReport.id)).where(AuditReport.risk_score >= 7))
        high_risk_count = high_risk_result.scalar()
        
        # Calculate average confidence
        avg_result = await db.execute(select(func.avg(AuditReport.confidence)))
        avg_confidence = avg_result.scalar() or 0
        
        return {
            "totalIpos": total_ipos,
            "avgConfidence": round(avg_confidence, 1),
            "highRisk": high_risk_count,
            "totalValue": "₹12.05K Cr"
        }
    except Exception as e:
        return {
            "totalIpos": 0,
            "avgConfidence": 0,
            "highRisk": 0,
            "totalValue": "₹0 Cr"
        }

@router.post("/manual-scraping")
async def trigger_manual_scraping():
    """Manually trigger IPO data scraping from SEBI and Chittorgarh"""
    try:
        result = await run_manual_scraping()
        return {
            "message": "Manual scraping completed successfully",
            "timestamp": result.get("timestamp"),
            "processed_ipos": result.get("processed_ipos", 0),
            "new_ipos": result.get("new_ipos", 0),
            "errors": result.get("errors", [])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

@router.get("/debug-ipos")
async def debug_ipos(db: Session = Depends(get_db)):
    """Debug endpoint to see what's in database"""
    try:
        result = await db.execute(select(IPO))
        ipos = result.scalars().all()
        
        debug_data = []
        for ipo in ipos:
            debug_data.append({
                "company_name": ipo.company_name,
                "timeline": ipo.timeline,
                "open_date": str(ipo.open_date) if ipo.open_date else None,
                "close_date": str(ipo.close_date) if ipo.close_date else None,
                "status": ipo.status,
                "gmp": ipo.gmp
            })
        
        return {"total": len(ipos), "ipos": debug_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/update-statuses")
async def update_ipo_statuses_endpoint(db: Session = Depends(get_db)):
    """Manually update IPO statuses based on dates"""
    try:
        from datetime import date
        today = date.today()
        updated_count = 0
        
        result = await db.execute(select(IPO))
        ipos = result.scalars().all()
        
        for ipo in ipos:
            if ipo.open_date and ipo.close_date:
                old_status = ipo.status
                if ipo.open_date <= today <= ipo.close_date:
                    ipo.status = "Live"
                elif today > ipo.close_date:
                    ipo.status = "Closed"
                elif today < ipo.open_date:
                    ipo.status = "Upcoming"
                
                if old_status != ipo.status:
                    updated_count += 1
        
        await db.commit()
        
        return {
            "message": "IPO statuses updated successfully",
            "updated_count": updated_count,
            "total_ipos": len(ipos)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status update failed: {str(e)}")

@router.post("/scheduler/start")
async def start_scheduler_endpoint():
    """Start the automatic scheduler"""
    from app.services.scheduler import start_scheduler, scheduler
    try:
        if not scheduler.running:
            start_scheduler()
            return {"message": "Scheduler started successfully", "status": "running"}
        else:
            return {"message": "Scheduler is already running", "status": "running"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start scheduler: {str(e)}")

@router.post("/scheduler/stop")
async def stop_scheduler_endpoint():
    """Stop the automatic scheduler"""
    from app.services.scheduler import scheduler
    try:
        if scheduler.running:
            scheduler.shutdown()
            return {"message": "Scheduler stopped successfully", "status": "stopped"}
        else:
            return {"message": "Scheduler is not running", "status": "stopped"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop scheduler: {str(e)}")

@router.get("/scheduler/status")
async def get_scheduler_status():
    """Get scheduler status and next run time"""
    from app.services.scheduler import scheduler
    try:
        jobs = scheduler.get_jobs()
        next_run = jobs[0].next_run_time if jobs else None
        return {
            "status": "running" if scheduler.running else "stopped",
            "jobs_count": len(jobs),
            "next_run": next_run.isoformat() if next_run else None,
            "interval": "6 hours"
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}

@router.get("/scraping-status")
async def get_scraping_status():
    """Get current scraping status and recent errors"""
    import os
    import json
    
    error_log_file = os.path.join("backend", "scraping_errors.json")
    recent_errors = []
    
    if os.path.exists(error_log_file):
        try:
            with open(error_log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
                if logs:
                    recent_errors = logs[-1].get("summary", {})
        except:
            pass
    
    return {
        "status": "ready",
        "last_run": "Not available",
        "next_scheduled": "Every 6 hours",
        "sources": ["SEBI", "Chittorgarh"],
        "recent_errors": recent_errors
    }

@router.get("/error-logs")
async def get_error_logs():
    """Get recent error logs from file"""
    import os
    import json
    
    error_log_file = os.path.join("backend", "scraping_errors.json")
    
    if not os.path.exists(error_log_file):
        return {"logs": [], "message": "No error logs found"}
    
    try:
        with open(error_log_file, 'r', encoding='utf-8') as f:
            logs = json.load(f)
        return {"logs": logs[-10:], "total_entries": len(logs)}  # Return last 10 entries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading log file: {str(e)}")

@router.get("/downloads/{filename}")
async def download_rhp_file(filename: str):
    """Download RHP file from downloads folder"""
    file_path = os.path.join("downloads", filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/pdf'
    )

@router.get("/rhp-files")
async def get_rhp_files():
    """Get list of available RHP files with company mapping"""
    import os
    downloads_dir = "downloads"
    
    if not os.path.exists(downloads_dir):
        return {"files": []}
    
    files = []
    for filename in os.listdir(downloads_dir):
        if filename.endswith('.pdf'):
            # Extract company name from filename
            company_name = filename.replace('-RHP.pdf', '').replace('-', ' ')
            files.append({
                "filename": filename,
                "company_name": company_name,
                "file_path": f"/api/downloads/{filename}"
            })
    
    return {"files": files}

@router.post("/rhp-chat-init")
async def initialize_rhp_chat(request: dict, db: Session = Depends(get_db)):
    """Initialize RHP chat with company context and GMP data"""
    try:
        company_name = request.get("company_name", "")
        
        # Get IPO data from database
        result = await db.execute(select(IPO).where(IPO.company_name == company_name))
        ipo = result.scalar_one_or_none()
        
        # Get GMP from database
        gmp_data = ipo.gmp if (ipo and ipo.gmp) else "Not available"
        
        # Check PDF status only, don't process
        pdf_loaded = False
        pdf_processing = False
        if company_name:
            safe_name = company_name.replace(' ', '_')
            if (safe_name in ai_service.rag_service.vector_stores or 
                safe_name in ai_service.rag_service.chunks_cache):
                pdf_loaded = True
            else:
                pdf_path = ai_service.find_company_pdf(company_name)
                if pdf_path:
                    pdf_processing = True
        
        if pdf_loaded:
            pdf_status = "✅ RHP ready"
        elif pdf_processing:
            pdf_status = "⏳ Processing in background..."
        else:
            pdf_status = "⚠️ RHP not found"
        
        init_prompt = f"""
Welcome! I'm your AI assistant for {company_name} IPO analysis.

📊 **Key Information:**
• Current GMP: {gmp_data}
• Issue Size: {ipo.issue_size if ipo else 'N/A'}
• Price Band: {ipo.price_band if ipo else 'N/A'}
• Status: {ipo.status if ipo else 'N/A'}
• Document Status: {pdf_status}

💡 **I can help you with:**
• Financial analysis from the prospectus
• Risk assessment and factors
• Business model evaluation
• Investment recommendations
• Comparison with market trends

❓ **Popular questions to get started:**
- "What are the key financial highlights?"
- "Analyze the main risk factors"
- "What's the company's competitive advantage?"
- "Should I invest in this IPO?"

Feel free to ask me anything about the prospectus!
        """
        
        return {"response": init_prompt}
        
    except Exception as e:
        return {"response": f"Welcome to {company_name} IPO Analysis! I have access to the prospectus document. Ask me about financials, risks, or business model."}

@router.post("/chat")
async def chat_with_ai(message: dict, db: Session = Depends(get_db)):
    """Chat endpoint for AI assistant with IPO context and RAG"""
    try:
        user_message = message.get("message", "")
        company_name = message.get("company_name", "")
        session_id = message.get("session_id", "default")
        
        # Initialize conversation history for session
        if session_id not in conversation_history:
            conversation_history[session_id] = []
        
        print(f"\n[CHAT] Message: {user_message[:50]}... Company: {company_name}")
        
        # Only process if not already done
        if company_name and company_name != "General IPO Analysis":
            safe_name = company_name.replace(' ', '_')
            if safe_name not in ai_service.rag_service.vector_stores and safe_name not in ai_service.rag_service.chunks_cache:
                pdf_path = ai_service.find_company_pdf(company_name)
                if pdf_path:
                    print(f"[CHAT] Processing PDF: {pdf_path}")
                    await ai_service.rag_service.process_pdf(company_name, pdf_path)
        
        # Get IPO data for context
        ipo_context = ""
        if company_name:
            result = await db.execute(select(IPO).where(IPO.company_name == company_name))
            ipo = result.scalar_one_or_none()
            if ipo:
                gmp_value = ipo.gmp if ipo.gmp else 'Not available'
                retail_quota = ipo.retail_quota if ipo.retail_quota else 'Not available'
                ipo_context = f"Company: {ipo.company_name}\nIssue Size: {ipo.issue_size}\nPrice Band: {ipo.price_band}\nRetail Quota: {retail_quota}\nStatus: {ipo.status}\nTimeline: {ipo.timeline}\nGMP (Grey Market Premium): {gmp_value}"
                print(f"[CHAT] IPO context loaded")
        
        # Get audit report for context
        audit_context = ""
        if company_name:
            result = await db.execute(select(AuditReport).where(AuditReport.company_name == company_name))
            report = result.scalar_one_or_none()
            if report:
                audit_context = f"Risk Score: {report.risk_score}/10\nConfidence: {report.confidence}%\nSummary: {report.summary}"
                print(f"[CHAT] Audit context loaded")
        
        # Get conversation history
        chat_history = conversation_history.get(session_id, [])[-5:]  # Last 5 exchanges
        
        response = await ai_service.chat_response(user_message, company_name, ipo_context, audit_context, chat_history)
        
        # Store in history
        conversation_history[session_id].append({"role": "user", "content": user_message})
        conversation_history[session_id].append({"role": "assistant", "content": response})
        
        # Keep only last 20 messages (10 exchanges)
        if len(conversation_history[session_id]) > 20:
            conversation_history[session_id] = conversation_history[session_id][-20:]
        
        return {
            "response": response,
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id
        }
    except Exception as e:
        print(f"[CHAT ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")