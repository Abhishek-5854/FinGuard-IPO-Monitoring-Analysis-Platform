import httpx
from bs4 import BeautifulSoup
from app.core.config import settings
from app.models.ipo import IPODocument, DataSource, ScrapingError
from typing import List
import os
import re
from urllib.parse import urlparse, parse_qs
from datetime import datetime

class SEBIScraper:
    def __init__(self):
        self.base_url = settings.SEBI_BASE_URL
        self.errors: List[ScrapingError] = []
        
    async def fetch_ipo_data(self) -> List[IPODocument]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                url = f"{self.base_url}/sebiweb/home/HomeAction.do?doListing=yes&sid=3&ssid=15&smid=11"
                print(f"Fetching URL: {url}")
                
                response = await client.get(url)
                print(f"Response status: {response.status_code}")
                
                # Save HTML for debugging
                with open('sebi_response.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print("HTML saved to sebi_response.html")
                
                soup = BeautifulSoup(response.text, 'html.parser')
                ipos = []
                
                # Find all IPO links in table
                table = soup.find('table', {'class': 'table'}) or soup.find('table')
                if not table:
                    print("No table found, searching all links")
                    links = soup.find_all('a')
                else:
                    links = table.find_all('a')
                
                print(f"Found {len(links)} links to process")
                
                for link in links:
                    try:
                        href = link.get('href', '')
                        text = link.get_text(strip=True)
                        
                        # Look for IPO document links
                        if any(keyword in text.lower() for keyword in ['rhp', 'draft', 'limited']) and href:
                            print(f"Processing IPO link: {text}")
                            
                            # Extract company name
                            company_name = re.sub(r'\s*-?\s*(RHP|rhp|Draft|DRAFT|Addendum).*$', '', text).strip()
                            
                            if company_name and len(company_name) > 3:
                                # Get date from parent row
                                date_text = "Unknown"
                                parent_row = link.find_parent('tr')
                                if parent_row:
                                    date_cell = parent_row.find('td')
                                    if date_cell:
                                        date_text = date_cell.get_text(strip=True)
                                
                                # Create full URL for wrapper page
                                wrapper_url = href
                                if href.startswith('/'):
                                    wrapper_url = f"{self.base_url}{href}"
                                elif not href.startswith('http'):
                                    wrapper_url = f"{self.base_url}/{href}"
                                
                                # Get PDF URL from wrapper page
                                pdf_url = await self.get_pdf_url_from_wrapper(client, wrapper_url)
                                
                                sebi_data = {
                                    "company_name": company_name,
                                    "issue_size": "TBD",
                                    "price_band": "TBD",
                                    "timeline": date_text,
                                    "status": "Filed",
                                    "document_url": pdf_url or wrapper_url,
                                    "scraped_at": datetime.now().isoformat()
                                }
                                
                                ipo = IPODocument(
                                    company_name=company_name,
                                    issue_size="TBD",
                                    price_band="TBD",
                                    timeline=date_text,
                                    status="Filed",
                                    document_url=pdf_url or wrapper_url,
                                    data_source=DataSource.SEBI,
                                    sebi_data=sebi_data
                                )
                                
                                # Check for duplicates
                                if not any(existing.company_name == company_name for existing in ipos):
                                    ipos.append(ipo)
                                    print(f"Added IPO: {company_name} - {date_text}")
                                    
                                    # Download PDF if we found the direct URL
                                    if pdf_url:
                                        await self.download_and_save_pdf(client, company_name, pdf_url)
                    
                    except Exception as e:
                        error = ScrapingError(
                            source="sebi",
                            error_type="link_processing_error",
                            error_message=f"Error processing link: {str(e)}",
                            company_name=text if 'text' in locals() else None
                        )
                        self.errors.append(error)
                        print(f"Error processing link: {e}")
                        continue
                
                print(f"Total IPOs found: {len(ipos)}")
                return ipos
                
            except Exception as e:
                error = ScrapingError(
                    source="sebi",
                    error_type="general_error",
                    error_message=f"Error fetching SEBI data: {str(e)}"
                )
                self.errors.append(error)
                print(f"Error fetching SEBI data: {e}")
                import traceback
                traceback.print_exc()
                return []
    
    async def get_pdf_url_from_wrapper(self, client: httpx.AsyncClient, wrapper_url: str) -> str:
        """Extract PDF URL from wrapper page iframe"""
        try:
            print(f"Fetching wrapper page: {wrapper_url}")
            response = await client.get(wrapper_url)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Look for iframe with PDF URL
                iframe = soup.find('iframe')
                if iframe and iframe.get('src'):
                    iframe_src = iframe.get('src')
                    print(f"Found iframe src: {iframe_src}")
                    
                    # Parse the file parameter from iframe src
                    if 'file=' in iframe_src:
                        # Extract file parameter value
                        if iframe_src.startswith('../../../web/?file='):
                            pdf_url = iframe_src.replace('../../../web/?file=', '')
                            print(f"Extracted PDF URL: {pdf_url}")
                            return pdf_url
                        else:
                            # Parse query parameters
                            parsed = urlparse(iframe_src)
                            params = parse_qs(parsed.query)
                            if 'file' in params:
                                pdf_url = params['file'][0]
                                print(f"Extracted PDF URL from params: {pdf_url}")
                                return pdf_url
            
        except Exception as e:
            error = ScrapingError(
                source="sebi",
                error_type="pdf_extraction_error",
                error_message=f"Error extracting PDF URL from {wrapper_url}: {str(e)}",
                file_url=wrapper_url
            )
            self.errors.append(error)
            print(f"Error extracting PDF URL from {wrapper_url}: {e}")
        
        return None
    
    async def download_and_save_pdf(self, client: httpx.AsyncClient, company_name: str, pdf_url: str):
        """Download and save PDF documents"""
        try:
            # Create downloads directory
            os.makedirs('downloads', exist_ok=True)
            
            # Clean filename
            safe_name = re.sub(r'[^\w\s-]', '', company_name).strip()
            safe_name = re.sub(r'[-\s]+', '-', safe_name)
            filename = f"downloads/{safe_name}-RHP.pdf"
            
            # Skip if file already exists
            if os.path.exists(filename):
                print(f"PDF already exists: {filename}")
                return
            
            print(f"Downloading PDF for {company_name} from {pdf_url}")
            response = await client.get(pdf_url, timeout=60.0)
            
            if response.status_code == 200:
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"PDF saved: {filename}")
            else:
                error = ScrapingError(
                    source="sebi",
                    error_type="download_error",
                    error_message=f"Failed to download PDF: HTTP {response.status_code}",
                    company_name=company_name,
                    file_url=pdf_url
                )
                self.errors.append(error)
                print(f"Failed to download PDF: {response.status_code}")
                
        except Exception as e:
            error = ScrapingError(
                source="sebi",
                error_type="download_error",
                error_message=f"Error downloading PDF for {company_name}: {str(e)}",
                company_name=company_name,
                file_url=pdf_url if 'pdf_url' in locals() else None
            )
            self.errors.append(error)
            print(f"Error downloading PDF for {company_name}: {e}")
    
    async def download_prospectus(self, company_name: str, doc_url: str) -> bytes:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(doc_url)
            return response.content
    
    def get_errors(self) -> List[ScrapingError]:
        return self.errors
    
    def clear_errors(self):
        self.errors = []