from typing import List, Dict, Optional, Tuple
from app.models.ipo import IPODocument, DataSource
from difflib import SequenceMatcher
import re

class DataMerger:
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
    
    def merge_ipo_data(self, sebi_ipos: List[IPODocument], chittorgarh_ipos: List[IPODocument]) -> List[IPODocument]:
        """Merge IPO data from SEBI and Chittorgarh sources"""
        merged_ipos = []
        matched_chittorgarh = set()
        
        for sebi_ipo in sebi_ipos:
            # Find matching IPO in Chittorgarh data
            match, similarity = self._find_best_match(sebi_ipo.company_name, chittorgarh_ipos)
            
            if match and similarity >= self.similarity_threshold:
                # Merge the data
                merged_ipo = self._merge_single_ipo(sebi_ipo, match)
                merged_ipos.append(merged_ipo)
                matched_chittorgarh.add(id(match))
            else:
                # No match found, keep SEBI data as is
                merged_ipos.append(sebi_ipo)
        
        # Add unmatched Chittorgarh IPOs
        for chittorgarh_ipo in chittorgarh_ipos:
            if id(chittorgarh_ipo) not in matched_chittorgarh:
                merged_ipos.append(chittorgarh_ipo)
        
        return merged_ipos
    
    def _find_best_match(self, company_name: str, candidates: List[IPODocument]) -> Tuple[Optional[IPODocument], float]:
        """Find the best matching company name"""
        best_match = None
        best_similarity = 0.0
        
        normalized_name = self._normalize_company_name(company_name)
        
        for candidate in candidates:
            candidate_normalized = self._normalize_company_name(candidate.company_name)
            similarity = SequenceMatcher(None, normalized_name, candidate_normalized).ratio()
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = candidate
        
        return best_match, best_similarity
    
    def _normalize_company_name(self, name: str) -> str:
        """Normalize company name for better matching"""
        # Remove common suffixes and prefixes
        name = re.sub(r'\b(Limited|Ltd|Private|Pvt|Company|Co|Inc|Corporation|Corp)\b', '', name, flags=re.IGNORECASE)
        # Remove extra whitespace and convert to lowercase
        name = re.sub(r'\s+', ' ', name.strip().lower())
        return name
    
    def _merge_single_ipo(self, sebi_ipo: IPODocument, chittorgarh_ipo: IPODocument) -> IPODocument:
        """Merge data from two IPO sources"""
        mismatches = []
        
        # Compare and merge fields
        merged_data = {
            "company_name": sebi_ipo.company_name,  # Prefer SEBI name
            "issue_size": self._merge_field("issue_size", sebi_ipo.issue_size, chittorgarh_ipo.issue_size, mismatches),
            "price_band": self._merge_field("price_band", sebi_ipo.price_band, chittorgarh_ipo.price_band, mismatches),
            "timeline": self._merge_timeline(sebi_ipo.timeline, chittorgarh_ipo.timeline, mismatches),
            "status": self._merge_field("status", sebi_ipo.status, chittorgarh_ipo.status, mismatches),
            "document_url": sebi_ipo.document_url,  # Prefer SEBI document
            "data_source": DataSource.MERGED,
            "sebi_data": {
                "company_name": sebi_ipo.company_name,
                "issue_size": sebi_ipo.issue_size,
                "price_band": sebi_ipo.price_band,
                "timeline": sebi_ipo.timeline,
                "status": sebi_ipo.status,
                "document_url": sebi_ipo.document_url
            },
            "chittorgarh_data": chittorgarh_ipo.chittorgarh_data or {
                "company_name": chittorgarh_ipo.company_name,
                "issue_size": chittorgarh_ipo.issue_size,
                "price_band": chittorgarh_ipo.price_band,
                "timeline": chittorgarh_ipo.timeline,
                "status": chittorgarh_ipo.status,
                "open_date": chittorgarh_ipo.open_date,
                "close_date": chittorgarh_ipo.close_date,
                "lot_size": chittorgarh_ipo.lot_size
            },
            "data_mismatches": mismatches if mismatches else None,
            "open_date": chittorgarh_ipo.open_date or "TBD",
            "close_date": chittorgarh_ipo.close_date or "TBD",
            "lot_size": chittorgarh_ipo.lot_size or "TBD"
        }
        
        return IPODocument(**merged_data)
    
    def _merge_field(self, field_name: str, sebi_value: str, chittorgarh_value: str, mismatches: List[str]) -> str:
        """Merge a single field and track mismatches"""
        if sebi_value == "TBD" and chittorgarh_value != "TBD":
            return chittorgarh_value
        elif chittorgarh_value == "TBD" and sebi_value != "TBD":
            return sebi_value
        elif sebi_value != chittorgarh_value and sebi_value != "TBD" and chittorgarh_value != "TBD":
            mismatches.append(f"{field_name}: SEBI='{sebi_value}' vs Chittorgarh='{chittorgarh_value}'")
            return sebi_value  # Prefer SEBI data
        else:
            return sebi_value
    
    def _merge_timeline(self, sebi_timeline: str, chittorgarh_timeline: str, mismatches: List[str]) -> str:
        """Merge timeline information"""
        if sebi_timeline == "Unknown" or sebi_timeline == "TBD":
            return chittorgarh_timeline
        elif chittorgarh_timeline == "Unknown" or chittorgarh_timeline == "TBD":
            return sebi_timeline
        elif sebi_timeline != chittorgarh_timeline:
            mismatches.append(f"timeline: SEBI='{sebi_timeline}' vs Chittorgarh='{chittorgarh_timeline}'")
            return chittorgarh_timeline  # Prefer Chittorgarh for dates as they're more detailed
        else:
            return sebi_timeline