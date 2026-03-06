# FinGuard Backend

FastAPI backend with Azure OpenAI integration and SEBI data scraping.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables in `.env`:
```
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=finguard
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_API_KEY=your_key
AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment
```

3. Start MongoDB locally or use MongoDB Atlas

4. Run the server:
```bash
python run.py
```

## Features

- Automatic SEBI IPO data fetching (every 6 hours)
- Azure OpenAI RAG analysis of prospectus documents
- MongoDB storage for IPOs and audit reports
- RESTful API endpoints for frontend integration
- File upload for manual prospectus analysis

## API Endpoints

- `GET /api/ipos` - Get all IPOs
- `GET /api/audit-reports` - Get all audit reports
- `GET /api/audit-reports/{company}` - Get specific audit report
- `POST /api/upload-prospectus` - Upload and analyze prospectus
- `GET /api/dashboard-stats` - Get dashboard statistics