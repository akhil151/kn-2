import re
import sys
import io

# AI-FREE PDF EXTRACTION
# Deterministic, rule-based text extraction from Indian electricity bills
# Future enhancement: OCR for image-based bills

class PDFExtractionResult:
    """Structured result for PDF extraction"""
    def __init__(self, kwh=None, cost=None, confidence=0.0, warnings=None):
        self.kwh = kwh
        self.cost = cost
        self.confidence = confidence  # 0-1 scale
        self.warnings = warnings or []
    
    def to_dict(self):
        """Convert to dict if successful"""
        if self.kwh is not None and self.confidence >= 0.5:
            return {"kwh": self.kwh, "cost": self.cost}
        return None
    
    def is_reliable(self):
        """Check if extraction is reliable enough to return"""
        return self.confidence >= 0.6 and self.kwh is not None


def extract_bill_data(file_bytes: bytes, mime_type: str):
    """
    Extract electricity bill data deterministically (no AI).
    
    Returns:
    - dict: {"kwh": float, "cost": float or None} on success
    - None: On extraction failure (will trigger HTTP 400)
    """
    print(f"[PDF] Starting extraction for {mime_type}", file=sys.stderr)
    
    try:
        if mime_type == "application/pdf":
            return _extract_from_pdf(file_bytes)
        else:
            # Images require OCR (not available for hackathon)
            print(f"[PDF] Image format not supported - requires OCR", file=sys.stderr)
            return None
            
    except Exception as e:
        import traceback
        traceback.print_exc(file=sys.stderr)
        print(f"[PDF ERROR] Unexpected error: {e}", file=sys.stderr)
        return None


def _extract_from_pdf(file_bytes: bytes):
    """
    Extract kWh and cost from PDF using pdfplumber.
    
    Steps:
    1. Extract ALL text from ALL pages
    2. Normalize text (lowercase, remove extra spaces)
    3. Try multiple regex patterns for kWh
    4. Try multiple regex patterns for cost
    5. Validate results
    6. Return only if confident
    """
    try:
        import pdfplumber
    except ImportError:
        print("[PDF ERROR] pdfplumber not installed", file=sys.stderr)
        return None
    
    try:
        # Step 1: Extract text from all pages
        pdf_file = io.BytesIO(file_bytes)
        full_text = ""
        
        with pdfplumber.open(pdf_file) as pdf:
            page_count = len(pdf.pages)
            print(f"[PDF] PDF has {page_count} pages", file=sys.stderr)
            
            for page_idx, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                full_text += page_text + "\n"
                print(f"[PDF] Page {page_idx + 1}: {len(page_text)} chars", file=sys.stderr)
        
        if not full_text.strip():
            print(f"[PDF] No text content found in PDF", file=sys.stderr)
            return None
        
        print(f"[PDF] Total extracted: {len(full_text)} characters", file=sys.stderr)
        
        # Step 2: Normalize text
        normalized = _normalize_text(full_text)
        print(f"[PDF] Normalized text: {len(normalized)} characters", file=sys.stderr)
        
        # Step 3 & 4: Extract kWh and cost
        kwh_result = _extract_kwh(normalized)
        cost_result = _extract_cost(normalized)
        
        print(f"[PDF] kWh extraction: {kwh_result} (confidence: {kwh_result.confidence if hasattr(kwh_result, 'confidence') else 'N/A'})", file=sys.stderr)
        print(f"[PDF] Cost extraction: {cost_result} (confidence: {cost_result.confidence if hasattr(cost_result, 'confidence') else 'N/A'})", file=sys.stderr)
        
        # Step 5: Validate and combine
        result = _validate_and_combine(kwh_result, cost_result)
        
        if result is None:
            print(f"[PDF] Validation failed - extraction not reliable", file=sys.stderr)
            return None
        
        print(f"[PDF] ✅ Successfully extracted: {result}", file=sys.stderr)
        return result
        
    except Exception as e:
        import traceback
        traceback.print_exc(file=sys.stderr)
        print(f"[PDF ERROR] {e}", file=sys.stderr)
        return None


def _normalize_text(text: str) -> str:
    """
    Normalize extracted text for reliable regex matching.
    
    - Convert to lowercase
    - Remove extra whitespace
    - Normalize currency symbols
    - Normalize number separators
    """
    # Lowercase
    text = text.lower()
    
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    
    # Normalize currency: all to ₹
    text = text.replace('rs.', '₹')
    text = text.replace('rs', '₹')
    text = text.replace('rupees', '₹')
    
    # Remove commas from numbers (for easier regex)
    # But keep them in labels
    text = re.sub(r'(\d),(\d)', r'\1\2', text)
    
    return text


def _extract_kwh(normalized_text: str) -> PDFExtractionResult:
    """
    Extract electricity units (kWh) using CONTEXT-STRICT regex patterns.
    
    Only matches patterns with explicit consumption/energy context.
    NO standalone number matching.
    
    Patterns to match:
    - "units consumed: 450"
    - "total consumption: 450"
    - "energy charges: 450 kwh"
    - "450 kwh" or "450 units"
    """
    
    # Debug: Show first 500 chars of text
    debug_text = normalized_text[:500] if len(normalized_text) > 500 else normalized_text
    print(f"[PDF-kWh] Searching in text: {debug_text}...", file=sys.stderr)
    
    # CONTEXT-STRICT patterns (no standalone numbers)
    # Ordered by specificity (most specific first)
    kwh_patterns = [
        # Pattern 1: Explicit label "units consumed" or "total consumption"
        # Examples: "Units Consumed: 450", "Total Consumption: 450 kWh"
        (r'(?:units?\s+consumed|total\s+consumption|energy\s+charges)[:\s]+(\d+\.?\d*)', 0.95),
        
        # Pattern 2: "consumption" label with context
        # Examples: "Consumption: 450", "Previous consumption: 320"
        (r'(?:consumption|usage)[:\s]+(\d{2,5}\.?\d*)', 0.90),
        
        # Pattern 3: Number followed by unit marker
        # Examples: "450 kwh", "350 units", "320 kWh"
        (r'(\d{2,5}\.?\d*)\s+(?:kwh|kw\.?h|units?)\b', 0.85),
        
        # Pattern 4: "energy" or "power" context
        # Examples: "Energy: 450", "Power consumed: 450"
        (r'(?:energy|power|electricity)\s+(?:consumed|charges)?[:\s]*(\d{2,5}\.?\d*)', 0.80),
        
        # Pattern 5: Bill section with "units" label
        # Examples: "units: 450", "u: 450", "un: 450"
        (r'(?:total\s+)?units?[:\s]+(\d{2,5}\.?\d*)', 0.75),
    ]
    
    for pattern, confidence in kwh_patterns:
        match = re.search(pattern, normalized_text, re.IGNORECASE)
        if match:
            try:
                kwh = float(match.group(1))
                print(f"[PDF-kWh] Pattern matched: {pattern}", file=sys.stderr)
                print(f"[PDF-kWh] Extracted value: {kwh}", file=sys.stderr)
                
                # Sanity check: realistic consumption range for India
                # Accept 50-10000 kWh per month
                if 50 <= kwh <= 10000:
                    print(f"[PDF-kWh] ✅ ACCEPTED: {kwh} with confidence {confidence}", file=sys.stderr)
                    return PDFExtractionResult(kwh=kwh, confidence=confidence)
                else:
                    print(f"[PDF-kWh] ❌ REJECTED: {kwh} outside range [50-10000]", file=sys.stderr)
                    
            except ValueError:
                print(f"[PDF-kWh] Could not convert to float: {match.group(1)}", file=sys.stderr)
                continue
    
    print(f"[PDF-kWh] ❌ NO MATCH: No kWh pattern matched", file=sys.stderr)
    return PDFExtractionResult(confidence=0.0)


def _extract_cost(normalized_text: str) -> PDFExtractionResult:
    """
    Extract electricity cost (₹) using multiple regex patterns.
    
    Patterns to match:
    - "₹2500"
    - "amount payable: ₹2500"
    - "total: rs 2500"
    - "bill amount: 2500"
    """
    
    cost_patterns = [
        # Currency symbol + amount (highest confidence)
        (r'(?:₹|rs\.?)\s*(\d{1,6}\.?\d*)', 0.95),
        
        # Label: amount format
        (r'(?:amount\s+payable|total\s+amount|bill\s+amount|current\s+bill)[:\s]*(?:₹|rs\.?)?\s*(\d{1,6}\.?\d*)', 0.90),
        
        # Generic "total" with amount
        (r'(?:^|\s)total[:\s]*(?:₹|rs\.?)?\s*(\d{1,6}\.?\d*)', 0.80),
        
        # Amount label with value
        (r'(?:payable|amount|bill)[:\s]*(\d{1,6}\.?\d*)', 0.75),
    ]
    
    for pattern, confidence in cost_patterns:
        match = re.search(pattern, normalized_text, re.IGNORECASE)
        if match:
            try:
                cost = float(match.group(1))
                print(f"[PDF-Cost] Pattern matched: {pattern}", file=sys.stderr)
                print(f"[PDF-Cost] Extracted value: {cost}", file=sys.stderr)
                
                # Sanity check: realistic cost range for India (₹500 to ₹100000)
                if 500 <= cost <= 100000:
                    print(f"[PDF-Cost] ✅ ACCEPTED: ₹{cost} with confidence {confidence}", file=sys.stderr)
                    return PDFExtractionResult(kwh=cost, confidence=confidence)
                else:
                    print(f"[PDF-Cost] ❌ REJECTED: ₹{cost} outside range [500-100000]", file=sys.stderr)
                    
            except ValueError:
                print(f"[PDF-Cost] Could not convert to float: {match.group(1)}", file=sys.stderr)
                continue
    
    print(f"[PDF-Cost] ⓘ NO MATCH: No cost pattern matched", file=sys.stderr)
    return PDFExtractionResult(confidence=0.0)


def _validate_and_combine(kwh_result: PDFExtractionResult, 
                         cost_result: PDFExtractionResult) -> dict:
    """
    Validate extracted values and combine into result.
    
    Rules:
    - kWh is REQUIRED (confidence >= 0.3, relaxed from 0.5)
    - Cost is OPTIONAL (confidence >= 0.4)
    - Return dict only if kWh is reliable AND in valid range
    """
    
    # Check if kWh extraction is reliable
    # RELAXED: confidence >= 0.3 (was 0.5) to catch more valid bills
    if kwh_result.kwh is None or kwh_result.confidence < 0.3:
        print(f"[PDF-Validate] ❌ kWh extraction not reliable (confidence: {kwh_result.confidence}, min: 0.3)", file=sys.stderr)
        return None
    
    # Validate kWh is in acceptable range
    if kwh_result.kwh < 50 or kwh_result.kwh > 10000:
        print(f"[PDF-Validate] ❌ kWh {kwh_result.kwh} outside valid range [50-10000]", file=sys.stderr)
        return None
    
    print(f"[PDF-Validate] ✅ kWh {kwh_result.kwh} ACCEPTED (confidence: {kwh_result.confidence})", file=sys.stderr)
    
    # Cost is optional, but check if we have it
    cost = None
    if cost_result.kwh is not None and cost_result.confidence >= 0.4:
        cost = cost_result.kwh  # Note: cost_result.kwh stores the cost value
        print(f"[PDF-Validate] ✅ Cost {cost} ACCEPTED (confidence: {cost_result.confidence})", file=sys.stderr)
    else:
        print(f"[PDF-Validate] ⓘ Cost not reliably extracted, will be null", file=sys.stderr)
    
    # Return validated result
    return {
        "kwh": round(kwh_result.kwh, 2),
        "cost": round(cost, 2) if cost else None
    }
