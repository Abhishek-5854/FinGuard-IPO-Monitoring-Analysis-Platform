# FinGuard Enhanced IPO Scraping System

## Overview
The FinGuard system now includes comprehensive IPO data collection from multiple sources with advanced error handling and data reconciliation capabilities.

## New Features

### 1. Multi-Source Data Collection
- **SEBI Scraper**: Collects official IPO documents and filing information
- **Chittorgarh Scraper**: Collects detailed IPO dates, lot sizes, and market data
- **Automatic Scheduling**: Runs every 6 hours to keep data current

### 2. Data Reconciliation
- **Smart Matching**: Uses fuzzy string matching to identify same companies across sources
- **Mismatch Detection**: Identifies and reports discrepancies between data sources
- **Data Merging**: Combines information from both sources for comprehensive IPO profiles

### 3. Error Handling & Notifications
- **Comprehensive Error Tracking**: Captures and categorizes all scraping errors
- **Email Notifications**: Sends detailed error reports to administrators
- **Console Logging**: Fallback notification system for immediate feedback
- **Download Failure Tracking**: Specifically tracks which PDF files failed to download

### 4. Enhanced Data Model
- **Multi-Source Support**: Tracks data origin (SEBI, Chittorgarh, or merged)
- **Mismatch Logging**: Stores detected data discrepancies
- **Extended Fields**: Includes open/close dates, lot sizes, and detailed metadata

## Configuration

### Environment Variables
Add these to your `.env` file:

```env
# Chittorgarh Configuration
CHITTORGARH_BASE_URL=https://www.chittorgarh.com
CHITTORGARH_IPO_URL=https://www.chittorgarh.com/ipo/

# Email Notifications
NOTIFICATION_EMAIL=your-email@company.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-smtp-username
SMTP_PASSWORD=your-smtp-password
```

## API Endpoints

### Manual Scraping
```http
POST /manual-scraping
```
Manually trigger data collection from both sources.

### Scraping Status
```http
GET /scraping-status
```
Get current scraping system status and configuration.

## Testing

Run the comprehensive test suite:
```bash
cd backend
python test_scraping.py
```

This will test:
- SEBI scraper functionality
- Chittorgarh scraper functionality
- Data merging and mismatch detection
- Notification system

## Error Types Tracked

### SEBI Errors
- `http_error`: HTTP request failures
- `link_processing_error`: Issues parsing IPO links
- `pdf_extraction_error`: Problems extracting PDF URLs
- `download_error`: PDF download failures
- `general_error`: Other SEBI-related errors

### Chittorgarh Errors
- `http_error`: HTTP request failures
- `parsing_error`: Table parsing issues
- `row_parsing_error`: Individual row processing errors
- `general_error`: Other Chittorgarh-related errors

### System Errors
- `document_analysis_error`: AI analysis failures
- `general_error`: Scheduler and system errors

## Data Mismatch Examples

The system detects and reports mismatches such as:
- Different issue sizes between sources
- Conflicting price bands
- Timeline discrepancies
- Status differences

## Notification Format

Email notifications include:
- **Summary**: Success/failure counts and mismatch statistics
- **Error Details**: Categorized by source with full error information
- **Data Mismatches**: List of detected discrepancies between sources
- **Timestamp**: When the scraping run occurred

## Architecture

```
┌─────────────────┐    ┌─────────────────┐
│   SEBI Scraper  │    │Chittorgarh      │
│                 │    │Scraper          │
└─────────┬───────┘    └─────────┬───────┘
          │                      │
          └──────┬─────────────────┘
                 │
         ┌───────▼───────┐
         │  Data Merger  │
         └───────┬───────┘
                 │
         ┌───────▼───────┐
         │   Database    │
         └───────┬───────┘
                 │
         ┌───────▼───────┐
         │ Notification  │
         │   Service     │
         └───────────────┘
```

## Monitoring

The system provides multiple monitoring capabilities:
1. **Real-time Console Logs**: Immediate feedback during scraping
2. **Email Alerts**: Detailed error reports sent to administrators
3. **API Status Endpoints**: Programmatic access to system status
4. **Database Logging**: Persistent error and mismatch tracking

## Best Practices

1. **Regular Monitoring**: Check email notifications for scraping issues
2. **Data Validation**: Review mismatch reports to ensure data quality
3. **Error Investigation**: Use detailed error logs to troubleshoot issues
4. **Manual Testing**: Run test script before deploying changes
5. **Configuration Backup**: Keep environment variables backed up

## Troubleshooting

### Common Issues

1. **No Email Notifications**
   - Check SMTP configuration in `.env`
   - Verify email credentials
   - Check firewall/network restrictions

2. **Scraping Failures**
   - Website structure changes may break scrapers
   - Network connectivity issues
   - Rate limiting by target websites

3. **Data Mismatches**
   - Different update frequencies between sources
   - Varying data formats and standards
   - Timing differences in data publication

### Debug Steps

1. Run the test script: `python test_scraping.py`
2. Check console logs for immediate errors
3. Review email notifications for detailed error reports
4. Use manual scraping endpoint for controlled testing
5. Examine database for stored error information