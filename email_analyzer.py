"""
Advanced Email Analysis Module
Comprehensive email security analysis with multiple checks
"""
import re
from url_analyzer import URLAnalyzer
from logger import setup_logger

logger = setup_logger(__name__)

class EmailAnalyzer:
    """Advanced email content analyzer"""
    
    def __init__(self):
        self.url_analyzer = URLAnalyzer()
        
        # Common phishing keywords
        self.urgency_keywords = [
            r'verify\s+(?:your\s+)?(?:account|identity|credentials)',
            r'confirm\s+(?:your\s+)?(?:account|identity|password)',
            r'update\s+(?:your\s+)?(?:account|payment)',
            r'click\s+(?:here|this\s+link)',
            r'act\s+now',
            r'urgent\s+action',
            r'suspend(?:ed)?',
            r'locked?\b',
            r'compromised',
            r'unusual\s+activity',
            r'invalid\s+(?:account|password)',
        ]
        
        self.phishing_phrases = [
            r'dear\s+(?:customer|user|valued)',
            r'from\s+(?:your\s+)?(?:bank|paypal|amazon|apple|google)',
            r're-enter\s+(?:your\s+)?(?:password|pin)',
            r'(?:click|tap)\s+(?:below|here)\s+(?:to\s+)?(?:confirm|verify)',
        ]
    
    def analyze_email(self, email_text, subject=""):
        """
        Comprehensive email analysis
        
        Args:
            email_text (str): Email body content
            subject (str): Email subject line
            
        Returns:
            dict: Detailed analysis results
        """
        analysis = {
            "urgency_score": 0,
            "phishing_indicators": [],
            "url_analysis": {},
            "attachment_warnings": [],
            "sender_warnings": [],
            "overall_risk": 0
        }
        
        # 1. Urgency check
        analysis["urgency_score"] = self._check_urgency_keywords(email_text, subject)
        
        # 2. Phishing phrase detection
        analysis["phishing_indicators"] = self._detect_phishing_phrases(email_text, subject)
        
        # 3. URL analysis
        analysis["url_analysis"] = self.url_analyzer.analyze_url_list(
            self.url_analyzer.extract_urls(email_text)
        )
        
        # 4. Check for suspicious patterns
        analysis["suspicious_patterns"] = self._check_suspicious_patterns(email_text)
        
        # 5. Calculate overall risk
        analysis["overall_risk"] = self._calculate_risk_score(analysis)
        
        return analysis
    
    def _check_urgency_keywords(self, text, subject):
        """Check for urgency keywords that indicate phishing"""
        combined_text = (text + " " + subject).lower()
        matches = 0
        
        for pattern in self.urgency_keywords:
            if re.search(pattern, combined_text, re.IGNORECASE):
                matches += 1
        
        # Score: 0-30
        return min(30, matches * 5)
    
    def _detect_phishing_phrases(self, text, subject):
        """Detect common phishing phrases"""
        combined_text = (text + " " + subject).lower()
        indicators = []
        
        for pattern in self.phishing_phrases:
            if re.search(pattern, combined_text, re.IGNORECASE):
                # Find the actual match for reporting
                match = re.search(pattern, combined_text, re.IGNORECASE)
                if match:
                    indicators.append(match.group(0).strip())
        
        return list(set(indicators))  # Remove duplicates
    
    def _check_suspicious_patterns(self, text):
        """Check for other suspicious patterns"""
        patterns = {
            "excessive_capitals": len(re.findall(r'[A-Z]{4,}', text)) > 5,
            "multiple_exclamation": text.count('!!!') > 2,
            "too_many_links": len(re.findall(r'https?://', text)) > 10,
            "requests_credentials": bool(re.search(r'(?:password|pin|cvv|ssn|bank\s+account)', text, re.IGNORECASE)),
            "requests_wire_transfer": bool(re.search(r'(?:wire\s+transfer|bank\s+transfer|urgent\s+payment)', text, re.IGNORECASE)),
            "misspelled_company": bool(re.search(r'(?:Amaz[o0]n|G00gle|Payp[a4]l|App[l1]e)', text, re.IGNORECASE)),
        }
        
        return [k for k, v in patterns.items() if v]
    
    def _calculate_risk_score(self, analysis):
        """Calculate overall risk score from components"""
        score = 0
        
        # URL risk contribution (max 35)
        if analysis["url_analysis"]["max_risk"] > 0:
            score += min(35, analysis["url_analysis"]["max_risk"])
        
        # Urgency score contribution (max 25)
        score += analysis["urgency_score"]
        
        # Phishing indicators contribution (max 25)
        score += min(25, len(analysis["phishing_indicators"]) * 5)
        
        # Suspicious patterns contribution (max 15)
        score += min(15, len(analysis["suspicious_patterns"]) * 2)
        
        return min(100, score)
    
    def check_sender_spoofing(self, sender_email, from_header=""):
        """
        Check for sender spoofing indicators
        
        Args:
            sender_email (str): Sender email address
            from_header (str): From header value
            
        Returns:
            dict: Spoofing analysis
        """
        analysis = {
            "is_suspicious": False,
            "issues": [],
            "risk_score": 0
        }
        
        if not sender_email:
            return analysis
        
        sender_lower = sender_email.lower()
        
        # Check 1: Display name doesn't match email domain
        if from_header and '<' in from_header:
            display_name = from_header.split('<')[0].strip().lower()
            domain = sender_email.split('@')[1].lower() if '@' in sender_email else ''
            
            if domain and display_name and domain not in display_name:
                analysis["issues"].append("Display name doesn't match sender domain")
                analysis["risk_score"] += 20
        
        # Check 2: Suspicious free email service claiming to be company
        free_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'aol.com']
        company_names = ['bank', 'paypal', 'amazon', 'apple', 'microsoft', 'google']
        
        for free_domain in free_domains:
            if free_domain in sender_lower:
                for company in company_names:
                    if company in sender_lower:
                        analysis["issues"].append(f"Company ({company}) using free email service")
                        analysis["risk_score"] += 30
                        break
        
        # Check 3: Very similar to known domains (typosquatting)
        legitimate_domains = ['amazon.com', 'paypal.com', 'apple.com', 'google.com']
        for legit_domain in legitimate_domains:
            if self._is_similar_domain(sender_lower, legit_domain):
                analysis["issues"].append(f"Domain similar to {legit_domain}")
                analysis["risk_score"] += 25
        
        analysis["is_suspicious"] = analysis["risk_score"] > 15
        analysis["risk_score"] = min(100, analysis["risk_score"])
        
        return analysis
    
    def _is_similar_domain(self, domain1, domain2):
        """Check if domains are similar (typosquatting detection)"""
        # Simple similarity check - could use Levenshtein distance for better results
        d1_parts = domain1.split('.')
        d2_parts = domain2.split('.')
        
        if len(d1_parts) < 2 or len(d2_parts) < 2:
            return False
        
        # Check main domain part
        main1 = d1_parts[-2]
        main2 = d2_parts[-2]
        
        # Simple edit distance check
        if abs(len(main1) - len(main2)) <= 2:
            # Check character similarity
            common_chars = sum(1 for a, b in zip(main1, main2) if a == b)
            similarity = common_chars / max(len(main1), len(main2))
            return similarity > 0.7
        
        return False
    
    def check_attachment_risk(self, filename):
        """
        Check attachment file for risk
        
        Args:
            filename (str): Attachment filename
            
        Returns:
            dict: Attachment risk assessment
        """
        result = {
            "filename": filename,
            "is_risky": False,
            "risk_type": "",
            "risk_score": 0
        }
        
        if not filename:
            return result
        
        filename_lower = filename.lower()
        
        # Dangerous executable extensions
        dangerous_exts = [
            '.exe', '.bat', '.cmd', '.com', '.pif', '.scr',  # Executables
            '.vbs', '.js', '.ps1', '.psm1',  # Scripts
            '.jar', '.app', '.deb', '.rpm',  # Other executables
        ]
        
        # Moderately risky office docs
        risky_office = [
            '.docm', '.xlsm', '.pptm',  # Macro-enabled Office
        ]
        
        for ext in dangerous_exts:
            if filename_lower.endswith(ext):
                result["is_risky"] = True
                result["risk_type"] = "Dangerous executable"
                result["risk_score"] = 90
                return result
        
        for ext in risky_office:
            if filename_lower.endswith(ext):
                result["is_risky"] = True
                result["risk_type"] = "Macro-enabled document"
                result["risk_score"] = 50
                return result
        
        # Double extension trick
        if filename_lower.count('.') >= 2:
            parts = filename_lower.split('.')
            if parts[-2] in ['pdf', 'doc', 'txt', 'jpg']:
                if parts[-1] in ['exe', 'bat', 'cmd', 'vbs']:
                    result["is_risky"] = True
                    result["risk_type"] = "Double extension trick"
                    result["risk_score"] = 85
        
        return result


# Utility function
email_analyzer = EmailAnalyzer()

def get_email_analysis(email_text, subject=""):
    """Get comprehensive email analysis"""
    return email_analyzer.analyze_email(email_text, subject)
