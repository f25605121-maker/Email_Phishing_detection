"""
Advanced URL and Link Analysis Module
Extracts URLs, validates them, and checks against known malicious sources
"""
import re
import requests
from urllib.parse import urlparse, parse_qs
from config import Config
from logger import setup_logger

logger = setup_logger(__name__)

class URLAnalyzer:
    """Analyzes URLs for phishing indicators"""
    
    def __init__(self):
        self.suspicious_domains = {
            'bit.ly', 'tinyurl.com', 'short.link',  # URL shorteners
            'account-verify.com', 'confirm-id.com',  # Phishing patterns
        }
        self.safe_browsing_api = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
    
    def extract_urls(self, text):
        """
        Extract all URLs from email text
        
        Args:
            text (str): Email content
            
        Returns:
            list: List of extracted URLs
        """
        url_pattern = r'https?://[^\s<>\[\]{}|\\^`"]*'
        urls = re.findall(url_pattern, text)
        return list(set(urls))  # Remove duplicates
    
    def extract_links_with_anchor_text(self, html_text):
        """
        Extract links and their anchor text (for HTML emails)
        
        Args:
            html_text (str): HTML email content
            
        Returns:
            list: List of dicts with 'url' and 'anchor_text'
        """
        # Simple regex for <a> tags
        link_pattern = r'<a\s+(?:[^>]*?\s+)?href=(["\'])([^"\']*)\1[^>]*?>([^<]*)<\/a>'
        matches = re.findall(link_pattern, html_text, re.IGNORECASE)
        
        links = []
        for match in matches:
            url = match[1]
            anchor_text = match[2].strip()
            links.append({
                "url": url,
                "anchor_text": anchor_text,
                "mismatch": self._check_url_mismatch(url, anchor_text)
            })
        return links
    
    def _check_url_mismatch(self, url, anchor_text):
        """Check if displayed text doesn't match actual URL"""
        try:
            domain_from_url = urlparse(url).netloc
            domain_from_text = urlparse(anchor_text).netloc if anchor_text.startswith('http') else None
            
            if domain_from_text and domain_from_url != domain_from_text:
                return True  # Mismatch detected
        except:
            pass
        return False
    
    def validate_url(self, url):
        """
        Validate URL structure and check for suspicious patterns
        
        Args:
            url (str): URL to validate
            
        Returns:
            dict: Validation results with risk score
        """
        result = {
            "url": url,
            "valid": False,
            "risk_score": 0,  # 0-100
            "issues": []
        }
        
        try:
            parsed = urlparse(url)
            result["valid"] = bool(parsed.scheme and parsed.netloc)
            
            domain = parsed.netloc.lower()
            
            # Check 1: URL shortener (suspicious)
            if any(shortener in domain for shortener in self.suspicious_domains):
                result["risk_score"] += 20
                result["issues"].append("Uses URL shortener")
            
            # Check 2: IP address instead of domain
            if self._is_ip_address(domain):
                result["risk_score"] += 25
                result["issues"].append("Uses IP address instead of domain")
            
            # Check 3: Suspicious port
            if ':' in domain:
                port = domain.split(':')[1]
                if port not in ['80', '443', '8080']:
                    result["risk_score"] += 15
                    result["issues"].append(f"Non-standard port: {port}")
            
            # Check 4: Too many subdomains (possible homograph attack)
            if domain.count('.') > 3:
                result["risk_score"] += 10
                result["issues"].append("Excessive subdomains")
            
            # Check 5: Unicode/IDN domains (homograph attacks)
            if self._is_homograph_domain(domain):
                result["risk_score"] += 30
                result["issues"].append("Possible homograph attack (Unicode domain)")
            
            # Check 6: Missing HTTPS
            if parsed.scheme != 'https':
                result["risk_score"] += 15
                result["issues"].append("Not HTTPS encrypted")
            
            # Clamp risk score
            result["risk_score"] = min(100, result["risk_score"])
            
        except Exception as e:
            logger.error(f"URL validation error for {url}: {str(e)}")
            result["valid"] = False
            result["issues"].append("Invalid URL format")
        
        return result
    
    def _is_ip_address(self, domain):
        """Check if domain is an IP address"""
        # Remove port if present
        domain = domain.split(':')[0]
        parts = domain.split('.')
        if len(parts) != 4:
            return False
        return all(part.isdigit() and 0 <= int(part) <= 255 for part in parts)
    
    def _is_homograph_domain(self, domain):
        """Check for unicode/IDN domains (homograph attacks)"""
        try:
            # If it's already ASCII, check for punycode encoding
            domain.encode('ascii')
            # If it's pure ASCII, not a unicode domain
            if 'xn--' in domain:
                return True  # Punycode encoded - suspicious
        except UnicodeEncodeError:
            return True  # Contains non-ASCII characters - suspicious
        return False
    
    def check_domain_reputation(self, domain):
        """
        Check domain reputation (stub - requires API key)
        
        Args:
            domain (str): Domain to check
            
        Returns:
            dict: Domain reputation info
        """
        result = {
            "domain": domain,
            "reputation": "unknown",
            "age": "unknown",
            "is_suspicious": False
        }
        
        # This would require external API integration
        # For now, return placeholder
        # TODO: Integrate with Google Safe Browsing API, VirusTotal, etc.
        
        return result
    
    def analyze_url_list(self, urls):
        """
        Analyze multiple URLs
        
        Args:
            urls (list): List of URLs
            
        Returns:
            dict: Analysis results and overall risk
        """
        analysis = {
            "total_urls": len(urls),
            "urls": [],
            "max_risk": 0,
            "average_risk": 0,
            "suspicious_count": 0
        }
        
        total_risk = 0
        for url in urls:
            validation = self.validate_url(url)
            analysis["urls"].append(validation)
            
            total_risk += validation["risk_score"]
            analysis["max_risk"] = max(analysis["max_risk"], validation["risk_score"])
            
            if validation["risk_score"] >= 50:
                analysis["suspicious_count"] += 1
        
        if len(urls) > 0:
            analysis["average_risk"] = total_risk / len(urls)
        
        return analysis


# Utility function for easy access
url_analyzer = URLAnalyzer()

def get_url_analysis(email_text):
    """Get URL analysis for email text"""
    urls = url_analyzer.extract_urls(email_text)
    return url_analyzer.analyze_url_list(urls)
