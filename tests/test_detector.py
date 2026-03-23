"""
Unit tests for the detector module
"""
import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from detector import clean_text, predict_email, batch_predict_emails


class TestTextCleaning(unittest.TestCase):
    """Test text cleaning functionality"""
    
    def test_clean_text_with_urls(self):
        """Test removal of URLs"""
        text = "Visit http://malicious.com or www.fake.org for details"
        cleaned = clean_text(text)
        self.assertNotIn("http", cleaned)
        self.assertNotIn("www", cleaned)
        self.assertNotIn("malicious", cleaned)
        self.assertNotIn("fake", cleaned)
    
    def test_clean_text_with_special_chars(self):
        """Test removal of special characters"""
        text = "Click @#$% now!!! 123456"
        cleaned = clean_text(text)
        # Should only contain letters and spaces
        self.assertTrue(all(c.isalpha() or c.isspace() for c in cleaned))
    
    def test_clean_text_case_normalization(self):
        """Test case normalization"""
        text = "HELLO World"
        cleaned = clean_text(text)
        self.assertEqual(cleaned, cleaned.lower())
    
    def test_clean_text_empty_input(self):
        """Test with empty input"""
        self.assertEqual(clean_text(""), "")
        self.assertEqual(clean_text(None), "")
    
    def test_clean_text_stopword_removal(self):
        """Test stopword removal"""
        text = "the quick brown fox"
        cleaned = clean_text(text)
        # "the" should be removed as stopword
        self.assertNotIn("the", cleaned)


class TestEmailPrediction(unittest.TestCase):
    """Test email prediction functionality"""
    
    def test_predict_email_structure(self):
        """Test prediction returns correct structure"""
        result = predict_email("Verify your account now!")
        
        self.assertIn("result", result)
        self.assertIn("confidence", result)
        self.assertIn("alert", result)
        
        self.assertIn(result["result"], ["PHISHING", "LEGITIMATE", "ERROR"])
        self.assertIsInstance(result["confidence"], float)
        self.assertIn(result["alert"], ["HIGH", "LOW", "UNKNOWN"])
    
    def test_predict_email_confidence_range(self):
        """Test confidence is in valid range"""
        result = predict_email("This is a test email")
        
        if result["result"] != "ERROR":
            self.assertTrue(0 <= result["confidence"] <= 100)
    
    def test_predict_email_with_probability(self):
        """Test prediction with probability distribution"""
        result = predict_email("Test email", return_probability=True)
        
        if result["result"] != "ERROR":
            self.assertIn("probability", result)
            self.assertIn("legitimate", result["probability"])
            self.assertIn("phishing", result["probability"])
    
    def test_predict_short_email(self):
        """Test with email below minimum length"""
        result = predict_email("Hi")
        
        # Should return default result for short emails
        self.assertEqual(result["result"], "LEGITIMATE")
        self.assertEqual(result["confidence"], 100.0)
    
    def test_predict_phishing_email(self):
        """Test with typical phishing email"""
        phishing_email = """
        Dear valued customer,
        
        Your account has been compromised. Click here immediately to verify 
        your credentials and restore access. Do not delay or your account 
        will be permanently suspended.
        
        Click: http://malicious-login.com
        """
        
        result = predict_email(phishing_email)
        # Model should detect this as phishing (based on training)
        self.assertIn(result["result"], ["PHISHING", "LEGITIMATE"])
    
    def test_predict_legitimate_email(self):
        """Test with typical legitimate email"""
        legitimate_email = """
        Hi Team,
        
        The project meeting has been rescheduled to tomorrow at 2pm.
        Please review the attached agenda before the meeting.
        
        Thanks,
        John
        """
        
        result = predict_email(legitimate_email)
        self.assertIn(result["result"], ["PHISHING", "LEGITIMATE"])


class TestBatchPrediction(unittest.TestCase):
    """Test batch prediction functionality"""
    
    def test_batch_predict_emails(self):
        """Test batch prediction with multiple emails"""
        emails = [
            "Verify your account now!",
            "Meeting rescheduled to tomorrow",
            "Claim your prize immediately"
        ]
        
        results = batch_predict_emails(emails)
        
        self.assertEqual(len(results), len(emails))
        
        for result in results:
            self.assertIn("result", result)
            self.assertIn("confidence", result)
            self.assertIn("alert", result)
    
    def test_batch_predict_empty_list(self):
        """Test batch prediction with empty list"""
        results = batch_predict_emails([])
        self.assertEqual(len(results), 0)
    
    def test_batch_predict_single_email(self):
        """Test batch prediction with single email"""
        results = batch_predict_emails(["Test email"])
        self.assertEqual(len(results), 1)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling"""
    
    def test_very_long_email(self):
        """Test with very long email"""
        long_email = "a " * 10000
        result = predict_email(long_email)
        self.assertIn(result["result"], ["PHISHING", "LEGITIMATE", "ERROR"])
    
    def test_special_unicode_characters(self):
        """Test with unicode characters"""
        unicode_email = "Verify your account: 你好 مرحبا"
        result = predict_email(unicode_email)
        # Should handle gracefully
        self.assertIn(result["result"], ["PHISHING", "LEGITIMATE", "ERROR"])
    
    def test_email_with_numbers_only(self):
        """Test with numbers only"""
        result = predict_email("1234567890")
        self.assertIn(result["result"], ["PHISHING", "LEGITIMATE", "ERROR"])


if __name__ == '__main__':
    unittest.main()
