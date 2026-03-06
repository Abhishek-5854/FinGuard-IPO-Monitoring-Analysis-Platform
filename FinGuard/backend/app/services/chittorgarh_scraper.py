import httpx
from bs4 import BeautifulSoup
from app.core.config import settings
from app.models.ipo import IPODocument, DataSource, ScrapingError
from typing import List, Optional
import re
from datetime import datetime

class ChittorgarhScraper:
    def __init__(self):
        self.base_url = settings.CHITTORGARH_BASE_URL
        self.ipo_url = settings.CHITTORGARH_IPO_URL
        self.errors: List[ScrapingError] = []
        
    async def fetch_ipo_data(self) -> List[IPODocument]:
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            try:
                print(f"Fetching Chittorgarh IPO data from: {self.ipo_url}")
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                response = await client.get(self.ipo_url, headers=headers)
                
                # Save HTML for debugging
                import os
                os.makedirs('scraped_pages', exist_ok=True)
                with open('scraped_pages/chittorgarh_main.html', 'w', encoding='utf-8') as f:
                    f.write(f"<!-- CHITTORGARH MAIN PAGE - {datetime.now()} -->\n")
                    f.write(response.text)
                print("Chittorgarh HTML saved to scraped_pages/chittorgarh_main.html")
                
                if response.status_code != 200:
                    error = ScrapingError(
                        source="chittorgarh",
                        error_type="http_error",
                        error_message=f"HTTP {response.status_code} when fetching IPO list"
                    )
                    self.errors.append(error)
                    return []
                
                soup = BeautifulSoup(response.text, 'html.parser')
                ipos = []
                
                # Find GMP table with IPO data
                tables = soup.find_all('table')
                
                for table in tables:
                    rows = table.find_all('tr')
                    if len(rows) > 1:
                        # Check if this is the GMP table by looking for headers
                        header_row = rows[0]
                        headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
                        
                        if 'IPO GMP' in ' '.join(headers) or 'Stock / IPO' in ' '.join(headers):
                            # This is the GMP table
                            for row in rows[1:]:  # Skip header
                                try:
                                    cells = row.find_all('td')
                                    if len(cells) >= 6:
                                        # Extract data from table cells
                                        company_cell = cells[0]
                                        company_link = company_cell.find('a')
                                        
                                        if company_link:
                                            company_name = company_link.get_text(strip=True)
                                            company_url = company_link.get('href', '')
                                            
                                            # Extract GMP, Price, Listing Gain, Date, Type
                                            gmp = cells[1].get_text(strip=True)
                                            ipo_price = cells[2].get_text(strip=True)
                                            listing_gain = cells[3].get_text(strip=True)
                                            date_info = cells[4].get_text(strip=True)
                                            ipo_type = cells[5].get_text(strip=True)
                                            
                                            # Only process Mainboard IPOs
                                            if 'Mainboard' in ipo_type:
                                                # Get additional details from company page
                                                issue_size, retail_quota, price_band, detailed_gmp, financials, gmp_history = await self._get_ipo_details(client, company_url)
                                                
                                                # Use table GMP if available, otherwise use detailed GMP
                                                final_gmp = gmp if gmp != '₹-' else detailed_gmp
                                                
                                                chittorgarh_data = {
                                                    "company_url": company_url,
                                                    "date": date_info,
                                                    "issue_size": issue_size,
                                                    "retail_quota": retail_quota,
                                                    "price_band": price_band,
                                                    "gmp": final_gmp,
                                                    "listing_gain": listing_gain,
                                                    "ipo_price": ipo_price,
                                                    "financials": financials,
                                                    "gmp_history": gmp_history,
                                                    "scraped_at": datetime.now().isoformat()
                                                }
                                                
                                                ipo = IPODocument(
                                                    company_name=company_name,
                                                    issue_size=issue_size,
                                                    price_band=price_band if price_band != 'TBD' else ipo_price,
                                                    timeline=date_info,
                                                    status="Upcoming" if date_info != "2025" else "Planned",
                                                    data_source=DataSource.CHITTORGARH,
                                                    chittorgarh_data=chittorgarh_data,
                                                    financials=financials if financials else None,
                                                    gmp_history=gmp_history if gmp_history else None,
                                                    open_date=date_info.split('-')[0].strip() if '-' in date_info else date_info,
                                                    close_date=date_info.split('-')[1].strip() if '-' in date_info else date_info
                                                )
                                                ipos.append(ipo)
                                                
                                except Exception as e:
                                    error = ScrapingError(
                                        source="chittorgarh",
                                        error_type="parsing_error",
                                        error_message=f"Error parsing table row: {str(e)}"
                                    )
                                    self.errors.append(error)
                                    continue
                
                print(f"Found {len(ipos)} IPOs from Chittorgarh")
                return ipos
                
            except Exception as e:
                error = ScrapingError(
                    source="chittorgarh",
                    error_type="general_error",
                    error_message=f"Error fetching Chittorgarh data: {str(e)}"
                )
                self.errors.append(error)
                return []
    
    async def _parse_ipo_row(self, cells) -> Optional[IPODocument]:
        try:
            # Extract company name (usually first cell)
            company_name = cells[0].get_text(strip=True)
            if not company_name or len(company_name) < 3:
                return None
            
            # Extract issue size (typically second or third cell)
            issue_size = cells[1].get_text(strip=True) if len(cells) > 1 else "TBD"
            
            # Extract price band
            price_band = cells[2].get_text(strip=True) if len(cells) > 2 else "TBD"
            
            # Extract dates (open/close dates)
            open_date = "TBD"
            close_date = "TBD"
            if len(cells) > 3:
                date_text = cells[3].get_text(strip=True)
                dates = self._parse_dates(date_text)
                open_date = dates.get('open', 'TBD')
                close_date = dates.get('close', 'TBD')
            
            # Extract status
            status = cells[4].get_text(strip=True) if len(cells) > 4 else "Active"
            
            # Extract lot size if available
            lot_size = cells[5].get_text(strip=True) if len(cells) > 5 else "TBD"
            
            chittorgarh_data = {
                "issue_size": issue_size,
                "price_band": price_band,
                "open_date": open_date,
                "close_date": close_date,
                "status": status,
                "lot_size": lot_size,
                "scraped_at": datetime.now().isoformat()
            }
            
            return IPODocument(
                company_name=company_name,
                issue_size=issue_size,
                price_band=price_band,
                timeline=f"{open_date} to {close_date}",
                status=status,
                data_source=DataSource.CHITTORGARH,
                chittorgarh_data=chittorgarh_data,
                open_date=open_date,
                close_date=close_date,
                lot_size=lot_size
            )
            
        except Exception as e:
            error = ScrapingError(
                source="chittorgarh",
                error_type="row_parsing_error",
                error_message=f"Error parsing IPO row: {str(e)}",
                company_name=cells[0].get_text(strip=True) if cells else "Unknown"
            )
            self.errors.append(error)
            return None
    
    def _parse_dates(self, date_text: str) -> dict:
        """Parse date strings from Chittorgarh format"""
        dates = {"open": "TBD", "close": "TBD"}
        
        try:
            # Common patterns: "01-Jan-2024 to 03-Jan-2024", "01/01/2024 - 03/01/2024"
            if " to " in date_text:
                parts = date_text.split(" to ")
                if len(parts) == 2:
                    dates["open"] = parts[0].strip()
                    dates["close"] = parts[1].strip()
            elif " - " in date_text:
                parts = date_text.split(" - ")
                if len(parts) == 2:
                    dates["open"] = parts[0].strip()
                    dates["close"] = parts[1].strip()
            else:
                # Single date, assume it's open date
                dates["open"] = date_text.strip()
                
        except Exception:
            pass
            
        return dates
    
    def get_errors(self) -> List[ScrapingError]:
        return self.errors
    
    async def _get_ipo_details(self, client: httpx.AsyncClient, company_url: str) -> tuple:
        """Get issue size, retail quota, price band, GMP, financials, and GMP history from company page"""
        try:
            if not company_url:
                return "TBD", "TBD", "TBD", "TBD", {}, []
            
            # Extract company slug from URL for GMP page
            company_slug = company_url.split('/')[-2].replace('-ipo-date-review-price-allotment-details', '')
                
            response = await client.get(company_url)
            if response.status_code == 200:
                # Save to separate file
                import os
                os.makedirs('scraped_pages', exist_ok=True)
                company_name = company_url.split('/')[-2].replace('-ipo-date-review-price-allotment-details', '')
                with open(f'scraped_pages/{company_name}.html', 'w', encoding='utf-8') as f:
                    f.write(f"<!-- {company_name.upper()} IPO DETAILS - {datetime.now()} -->\n")
                    f.write(response.text)
                print(f"Saved scraped_pages/{company_name}.html")
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Get meta description which contains structured data
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                text = meta_desc.get('content', '') if meta_desc else ''
                
                # Also get page text as fallback
                page_text = soup.get_text()
                combined_text = text + ' ' + page_text
                
                issue_size = "TBD"
                retail_quota = "TBD"
                price_band = "TBD"
                gmp = "TBD"
                financials = {}
                gmp_history = []
                
                import re
                
                # Issue size patterns - prioritize meta description format
                size_patterns = [
                    r'raise around ₹([\d,]+(?:\.\d+)?\s*crores?)',
                    r'Issue Size[:\s]*₹?([\d,]+(?:\.\d+)?\s*(?:crore|cr))',
                    r'IPO Size[:\s]*₹?([\d,]+(?:\.\d+)?\s*(?:crore|cr))'
                ]
                for pattern in size_patterns:
                    match = re.search(pattern, combined_text, re.IGNORECASE)
                    if match:
                        issue_size = f"₹{match.group(1)} crores"
                        break
                
                # Retail quota patterns - prioritize meta description format
                retail_patterns = [
                    r'retail quota is (\d+%)',
                    r'Retail[\s\w]*[:\s]*([\d,]+(?:\.\d+)?%)',
                    r'Individual[\s\w]*[:\s]*([\d,]+(?:\.\d+)?%)',
                    r'Retail Portion[:\s]*([\d,]+(?:\.\d+)?%)'
                ]
                for pattern in retail_patterns:
                    match = re.search(pattern, combined_text, re.IGNORECASE)
                    if match:
                        retail_quota = match.group(1)
                        break
                
                # Default to 10% if not found
                if retail_quota == "TBD":
                    retail_quota = "10%"
                
                # Price band patterns - prioritize meta description format
                price_patterns = [
                    r'price band is ₹([\d,]+\s*to\s*₹[\d,]+)',
                    r'Price Band[:\s]*₹?([\d,]+-[\d,]+)',
                    r'IPO Price[:\s]*₹?([\d,]+-[\d,]+)'
                ]
                for pattern in price_patterns:
                    match = re.search(pattern, combined_text, re.IGNORECASE)
                    if match:
                        price_band = f"₹{match.group(1)}"
                        break
                
                # GMP patterns
                gmp_patterns = [
                    r'GMP[:\s]*₹?([\d,]+)',
                    r'Grey Market Premium[:\s]*₹?([\d,]+)',
                    r'Premium[:\s]*₹?([\d,]+)'
                ]
                for pattern in gmp_patterns:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        gmp = f"₹{match.group(1)}"
                        break
                
                # Extract financials
                financials = self._extract_financials(combined_text)
                
                # Fetch GMP history from GMP-specific page
                gmp_url = f"https://ipowatch.in/{company_slug}-ipo-gmp-grey-market-premium/"
                gmp_history = await self._fetch_gmp_history(client, gmp_url)
                
                return issue_size, retail_quota, price_band, gmp, financials, gmp_history
        except Exception:
            pass
        
        return "TBD", "TBD", "TBD", "TBD", {}, []
    
    def _extract_financials(self, text: str) -> dict:
        """Extract financial KPIs from page text"""
        financials = {}
        
        kpi_patterns = {
            'ROE': r'ROE[:\s]*\(?([\d.\-]+)\)?%',
            'ROCE': r'ROCE[:\s]*\(?([\d.\-]+)\)?%',
            'EBITDA_Margin': r'EBITDA\s+Margin[:\s]*\(?([\d.\-]+)\)?%',
            'PAT_Margin': r'PAT\s+Margin[:\s]*\(?([\d.\-]+)\)?%',
            'Debt_to_Equity': r'Debt\s+to\s+equity\s+ratio[:\s]*([\d.]+)',
            'EPS': r'Earning\s+Per\s+Share[:\s]*₹?\(?([\d.\-]+)\)?',
            'PE_Ratio': r'Price/Earning\s+P/E\s+Ratio[:\s]*([\d.]+|N/A)',
            'RoNW': r'Return\s+on\s+Net\s+Worth[:\s]*\(?([\d.\-]+)\)?%',
            'NAV': r'Net\s+Asset\s+Value[:\s]*₹?([\d.]+)'
        }
        
        for key, pattern in kpi_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                financials[key] = match.group(1)
        
        return financials
    
    def _extract_pdf_text(self, pdf_path: str) -> str:
        """Extract text from PDF with table support"""
        text = ""
        
        # Try pdfplumber first for better table extraction
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
                        
                        # Extract tables
                        tables = page.extract_tables()
                        for table in tables:
                            for row in table:
                                if row:
                                    text += " | ".join([str(cell) if cell else "" for cell in row]) + "\n"
                            text += "\n"
                return text
            except Exception as e:
                print(f"[WARNING] pdfplumber failed: {e}, falling back to PyPDF2")
        
        # Fallback to PyPDF2
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        
        return text
    
    def _semantic_chunk(self, text: str) -> List[str]:
        """Semantic chunking using LangChain"""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len
        )
        return splitter.split_text(text)
    
    async def _fetch_gmp_history(self, client: httpx.AsyncClient, gmp_url: str) -> list:
        """Fetch GMP history from GMP-specific page"""
        gmp_history = []
        
        try:
            print(f"Fetching GMP history from: {gmp_url}")
            response = await client.get(gmp_url)
            print(f"GMP page status: {response.status_code}")
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                tables = soup.find_all('table')
                print(f"Found {len(tables)} tables on GMP page")
                
                for idx, table in enumerate(tables):
                    rows = table.find_all('tr')
                    if len(rows) > 1:
                        header_row = rows[0]
                        headers = [th.get_text(strip=True).lower() for th in header_row.find_all(['th', 'td'])]
                        headers_text = ' '.join(headers)
                        print(f"Table {idx} headers: {headers_text[:100]}")
                        print(f"Table {idx} has {len(rows)} rows")
                        
                        if ('date' in headers_text or 'day' in headers_text) and 'gmp' in headers_text:
                            print(f"Found GMP history table at index {idx}")
                            for row_idx, row in enumerate(rows[1:]):
                                cells = row.find_all('td')
                                print(f"Row {row_idx}: {len(cells)} cells")
                                if len(cells) >= 2:
                                    date = cells[0].get_text(strip=True)
                                    gmp_value = cells[1].get_text(strip=True)
                                    print(f"  Date: '{date}', GMP: '{gmp_value}'")
                                    
                                    if date and gmp_value and date.lower() not in ['date', 'day']:
                                        entry = {'date': date, 'gmp': gmp_value}
                                        gmp_history.append(entry)
                                        print(f"  ✓ Added: {entry}")
                            
                            if gmp_history:
                                print(f"✓ Extracted {len(gmp_history)} GMP history entries: {gmp_history}")
                                break
            else:
                print(f"Failed to fetch GMP page: {response.status_code}")
        except Exception as e:
            print(f"Error fetching GMP history from {gmp_url}: {e}")
            import traceback
            traceback.print_exc()
        
        if not gmp_history:
            print(f"No GMP history found for {gmp_url}")
        
        return gmp_history
    
    def get_errors(self) -> List[ScrapingError]:
        return self.errors
    
    def clear_errors(self):
        self.errors = []