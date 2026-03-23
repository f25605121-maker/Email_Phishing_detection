from flask import Flask, render_template, request, jsonify, redirect, url_for
from datetime import datetime
import os
from config import Config
from logger import setup_logger, log_detection as log_detection_event

try:
    from detector import predict_email, clean_text, model, vectorizer
except Exception as e:
    print(f"ERROR: Failed to load detector module: {e}")
    print("Please ensure the model files exist:")
    print(f"  - {Config.MODEL_PATH}")
    print(f"  - {Config.VECTORIZER_PATH}")
    print("Run 'python main.py' to train the model first.")
    raise

# Import advanced analysis modules
try:
    from url_analyzer import URLAnalyzer
    from email_analyzer import EmailAnalyzer
    from database import Database
except ImportError as e:
    print(f"WARNING: Advanced analysis modules not fully available: {e}")
    URLAnalyzer = None
    EmailAnalyzer = None
    Database = None

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
flow = None
app.config.update(Config.__dict__)

logger = setup_logger("phishing_detection.app")

# Initialize analysis tools
url_analyzer = URLAnalyzer() if URLAnalyzer else None
email_analyzer = EmailAnalyzer() if EmailAnalyzer else None
db = Database() if Database else None

def log_detection(email_text, result):
    """Log detection event using structured logger"""
    preview = email_text[:100].replace('\n', ' ')
    log_detection_event(
        logger,
        preview,
        result["result"],
        result["confidence"],
        source="web_api",
        alert_level=result["alert"]
    )

def read_recent_logs(num_lines=10):
    """Read recent log entries"""
    log_file = Config.LOG_FILE_PATH
    
    if not os.path.exists(log_file):
        return []
    
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
        
        return all_lines[-num_lines:][::-1]  # Last N lines, reversed
    except Exception as e:
        logger.error(f"Failed to read logs: {str(e)}")
        return []

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard - same as index"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Predict email"""
    data = request.json
    email_text = data.get('email', '')
    
    if not email_text:
        return jsonify({"error": "No email provided"}), 400
    
    result = predict_email(email_text)
    log_detection(email_text, result)
    
    return jsonify(result)

@app.route('/logs', methods=['GET'])
def get_logs():
    """Get recent logs"""
    logs = read_recent_logs(20)
    return jsonify({"logs": logs})

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get detection statistics"""
    log_file = Config.LOG_FILE_PATH
    
    if not os.path.exists(log_file):
        return jsonify({
            "total": 0,
            "phishing": 0,
            "legitimate": 0,
            "phishing_rate": 0
        })
    
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        total = len(lines)
        # Count only JSON detection results, not logger names
        phishing = sum(1 for line in lines if '"detection_result": "PHISHING"' in line)
        legitimate = sum(1 for line in lines if '"detection_result": "LEGITIMATE"' in line)
        phishing_rate = (phishing / total * 100) if total > 0 else 0
        
        return jsonify({
            "total": total,
            "phishing": phishing,
            "legitimate": legitimate,
            "phishing_rate": round(phishing_rate, 2)
        })
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        return jsonify({
            "total": 0,
            "phishing": 0,
            "legitimate": 0,
            "phishing_rate": 0
        })

@app.route('/scan_gmail', methods=['GET'])
def scan_gmail():
    """Authenticate and scan Gmail"""
    try:
        from logger import setup_logger as setup_gmail_logger
        gmail_logger = setup_gmail_logger("phishing_detection.gmail")
        
        # Check for credentials file
        if not os.path.exists('credentials.json'):
             return jsonify({"error": "Missing 'credentials.json'. Please add it to the project folder."}), 400

        # Check if auth is needed
        from gmail_scanner import get_gmail_service, fetch_gmail_messages
        service = get_gmail_service()
        if not service:
             return jsonify({"auth_needed": True}), 401

        # Get count from query params
        try:
            count = int(request.args.get('count', 20))
            if count < 1 or count > 100: count = 20 # Safety: clamp to valid range
        except ValueError:
            count = 20

        # Scan Gmail
        results = fetch_gmail_messages(service, model, vectorizer, count=count)
        
        if results is None:
            gmail_logger.error("Failed to fetch emails from Gmail API")
            return jsonify({"error": "Failed to fetch emails from Gmail API"}), 500
            
        phishing_count = sum(1 for r in results if r['result'] == "PHISHING")
        gmail_logger.info(f"Gmail scan completed: {len(results)} emails, {phishing_count} phishing detected")
        
        return jsonify({
            "total": len(results),
            "phishing_count": phishing_count,
            "emails": results,
            "status": "success",
            "timestamp": datetime.now().isoformat()
        })

    except ImportError as e:
        logger.error(f"Import error in scan_gmail: {str(e)}")
        return jsonify({"error": "Gmail module not properly configured"}), 500
    except Exception as e:
        logger.error(f"Error in scan_gmail: {str(e)}")
        return jsonify({"error": f"Server Error: {str(e)}"}), 500

@app.route('/gmail_account', methods=['GET'])
def gmail_account():
    """Get authenticated Gmail account info (Fast)"""
    try:
        from gmail_scanner import get_gmail_service, get_user_profile
        service = get_gmail_service()
        if not service:
            return jsonify({"auth_needed": True}), 401
            
        email = get_user_profile(service)
        return jsonify({
            "status": "connected",
            "email": email
        })
    except Exception as e:
        logger.error(f"Error in gmail_account: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/gmail_stats', methods=['GET'])
def gmail_stats():
    """Get Gmail scan stats (Slow - runs in background)"""
    try:
        from gmail_scanner import get_gmail_service, get_inbox_stats
        service = get_gmail_service()
        if not service:
            return jsonify({"error": "Auth needed"}), 401
            
        # Get stats (this takes time - limit scan to 30 emails for speed)
        stats = get_inbox_stats(service, model, vectorizer, scan_limit=30)
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error in gmail_stats: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/google_auth_url')
def google_auth_url():
    """Generate the Google OAuth URL"""
    global flow
    try:
        from gmail_scanner import create_auth_flow
        # Use _external=True to get absolute URL (http://localhost:port/oauth2callback)
        redirect_uri = url_for('oauth2callback', _external=True)
        
        flow = create_auth_flow(redirect_uri)
        
        # Access type offline to get refresh token
        auth_url, _ = flow.authorization_url(prompt='consent', access_type='offline')
        
        logger.info(f"Generated OAuth URL for redirect: {redirect_uri}")
        return jsonify({"url": auth_url})
    except FileNotFoundError as e:
        logger.error(f"Missing credentials file: {str(e)}")
        return jsonify({"error": "Please upload credentials.json file first"}), 400
    except Exception as e:
        logger.error(f"Error generating OAuth URL: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/oauth2callback')
def oauth2callback():
    """Handle the callback from Google"""
    global flow
    if not flow:
         logger.warning("OAuth2 callback: flow object missing")
         return redirect(url_for('index')) # Session lost or restart
    try:
        from gmail_scanner import save_credentials
        # Fetch token using the full URL
        flow.fetch_token(authorization_response=request.url)
        creds = flow.credentials
        save_credentials(creds)
        logger.info(f"OAuth2 authentication successful for {creds.client_id}")
        
        # Return a simple close script
        return """
        <html><body style="background:#0f172a; color:white; font-family:sans-serif; display:flex; flex-direction:column; align-items:center; justify-content:center; height:100vh;">
            <div style="background:rgba(255,255,255,0.1); padding:40px; border-radius:15px; text-align:center;">
                <h1 style="color:#10b981; margin-bottom:10px;">Authentication Successful!</h1>
                <p style="color:#cbd5e1;">You can close this window and return to the dashboard.</p>
                <script>
                    setTimeout(function() { window.close(); }, 2000);
                </script>
            </div>
        </body></html>
        """
    except Exception as e:
        logger.error(f"OAuth2 callback error: {str(e)}")
        return f"<html><body style='background:#0f172a; color:white; text-align:center;'><h1 style='color:#ef4444;'>Authentication Error</h1><p>{e}</p></body></html>"

@app.route('/scan_inbox', methods=['POST'])
def scan_inbox():
    """Connect to IMAP and scan inbox"""
    from imap_connector import connect_imap, fetch_recent_emails
    
    data = request.json
    server = data.get('server')
    user_email = data.get('email')
    password = data.get('password')
    
    if not all([server, user_email, password]):
        return jsonify({"error": "Missing credentials"}), 400
    
    try:
        limit = int(data.get('limit', 10))
        if limit < 1 or limit > 100:
            limit = 10
    except (ValueError, TypeError):
        limit = 10
        
    # Connect
    mail, error = connect_imap(server, user_email, password)
    if error:
        logger.warning(f"IMAP connection failed for {user_email}: {error}")
        return jsonify({"error": f"Connection failed: {error}"}), 401
        
    # Fetch
    emails = fetch_recent_emails(mail, limit)
    
    # Analyze
    analyzed_emails = []
    phishing_count = 0
    
    for email_data in emails:
        # Use existing prediction logic
        body_text = email_data['body']
        if not body_text:
            body_text = email_data['subject'] + " " + email_data['preview']
            
        result = predict_email(body_text)
        
        if result['result'] == 'PHISHING':
            phishing_count += 1
            
        analyzed_emails.append({
            "id": email_data['id'],
            "subject": email_data['subject'],
            "sender": email_data['sender'],
            "date": email_data['date'],
            "preview": email_data['preview'],
            "result": result['result'],
            "confidence": result['confidence'],
            "alert": result['alert']
        })
        
        # Optional: Log meaningful threats from real inbox
        if result['result'] == 'PHISHING':
            log_detection(f"[INBOX SCAN] {email_data['subject']}", result)

    try:
        mail.logout()
    except:
        pass
        
    return jsonify({
        "total": len(analyzed_emails),
        "phishing_count": phishing_count,
        "emails": analyzed_emails
    })

# Advanced Analysis API Endpoints

@app.route('/api/analyze/advanced', methods=['POST'])
def analyze_advanced():
    """Comprehensive email analysis with all features"""
    data = request.json
    email_text = data.get('email', '')
    
    if not email_text:
        return jsonify({"error": "No email provided"}), 400
    
    try:
        # Basic prediction
        basic_result = predict_email(email_text)
        
        result = {
            "basic_prediction": basic_result,
            "timestamp": datetime.now().isoformat()
        }
        
        # URL Analysis
        if url_analyzer:
            try:
                urls = url_analyzer.extract_urls(email_text)
                url_analysis = url_analyzer.analyze_url_list(urls)
                result["url_analysis"] = url_analysis
            except Exception as e:
                logger.warning(f"URL analysis failed: {str(e)}")
                result["url_analysis"] = {"error": str(e), "urls_found": 0}
        
        # Email Content Analysis
        if email_analyzer:
            try:
                advanced_analysis = email_analyzer.analyze_email(email_text)
                result["email_analysis"] = advanced_analysis
            except Exception as e:
                logger.warning(f"Email analysis failed: {str(e)}")
                result["email_analysis"] = {"error": str(e)}
        
        # Store in database
        if db:
            try:
                db.insert_email(
                    email_hash=hash(email_text),
                    sender="api_user",
                    subject=email_text[:100],
                    prediction_result=basic_result['result'],
                    confidence=basic_result['confidence'],
                    url_analysis=str(result.get("url_analysis", {}))
                )
            except Exception as e:
                logger.warning(f"Database insertion failed: {str(e)}")
        
        log_detection(email_text, basic_result)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Advanced analysis error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze/urls', methods=['POST'])
def analyze_urls():
    """Analyze URLs in email"""
    if not url_analyzer:
        return jsonify({"error": "URL analyzer not available"}), 503
    
    data = request.json
    email_text = data.get('email', '')
    
    if not email_text:
        return jsonify({"error": "No email provided"}), 400
    
    try:
        urls = url_analyzer.extract_urls(email_text)
        analysis = url_analyzer.analyze_url_list(urls)
        return jsonify(analysis)
    except Exception as e:
        logger.error(f"URL analysis error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze/content', methods=['POST'])
def analyze_content():
    """Analyze email content for phishing indicators"""
    if not email_analyzer:
        return jsonify({"error": "Email analyzer not available"}), 503
    
    data = request.json
    email_text = data.get('email', '')
    
    if not email_text:
        return jsonify({"error": "No email provided"}), 400
    
    try:
        analysis = email_analyzer.analyze_email(email_text)
        return jsonify(analysis)
    except Exception as e:
        logger.error(f"Content analysis error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Submit user feedback for false positives/negatives"""
    if not db:
        return jsonify({"error": "Database not available"}), 503
    
    data = request.json
    email_hash = data.get('email_hash')
    actual_label = data.get('actual_label')  # 'PHISHING' or 'LEGITIMATE'
    predicted_label = data.get('predicted_label')
    user_comment = data.get('comment', '')
    
    if not all([email_hash, actual_label, predicted_label]):
        return jsonify({"error": "Missing required fields"}), 400
    
    if actual_label not in ['PHISHING', 'LEGITIMATE']:
        return jsonify({"error": "Invalid label"}), 400
    
    try:
        db.insert_feedback(
            email_hash=email_hash,
            user_correction=actual_label,
            predicted_label=predicted_label,
            comment=user_comment
        )
        logger.info(f"Feedback recorded: {predicted_label} -> {actual_label}")
        return jsonify({"status": "success", "message": "Feedback recorded"})
    except Exception as e:
        logger.error(f"Feedback submission error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/analytics/dashboard', methods=['GET'])
def get_dashboard_analytics():
    """Get comprehensive dashboard analytics"""
    if not db:
        return jsonify({"error": "Database not available"}), 503
    
    try:
        stats = db.get_statistics()
        feedback_accuracy = db.get_feedback_accuracy()
        false_positives = db.get_false_positives(limit=10)
        false_negatives = db.get_false_negatives(limit=10)
        time_series = db.get_time_series_data(days=30)
        
        return jsonify({
            "statistics": stats,
            "feedback_accuracy": feedback_accuracy,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "time_series": time_series
        })
    except Exception as e:
        logger.error(f"Dashboard analytics error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/analytics/time-series', methods=['GET'])
def get_time_series():
    """Get time-series data for charts"""
    if not db:
        return jsonify({"error": "Database not available"}), 503
    
    try:
        days = request.args.get('days', 30, type=int)
        if days < 1 or days > 365:
            days = 30
        
        data = db.get_time_series_data(days=days)
        return jsonify(data)
    except Exception as e:
        logger.error(f"Time-series error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/analytics/accuracy', methods=['GET'])
def get_accuracy():
    """Get accuracy metrics from user feedback"""
    if not db:
        return jsonify({"error": "Database not available"}), 503
    
    try:
        accuracy = db.get_feedback_accuracy()
        return jsonify(accuracy)
    except Exception as e:
        logger.error(f"Accuracy error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    """Export statistics as CSV"""
    if not db:
        return jsonify({"error": "Database not available"}), 503
    
    try:
        import csv
        from io import StringIO
        
        stats = db.get_statistics()
        
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Date', 'Total', 'Phishing', 'Legitimate', 'Phishing_Rate'])
        
        for item in stats.get('daily_stats', []):
            writer.writerow([
                item.get('date'),
                item.get('total'),
                item.get('phishing'),
                item.get('legitimate'),
                item.get('phishing_rate')
            ])
        
        return output.getvalue(), 200, {'Content-Disposition': 'attachment; filename=phishing_stats.csv'}
    except Exception as e:
        logger.error(f"CSV export error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/export/report', methods=['GET'])
def export_report():
    """Export comprehensive report as JSON"""
    if not db:
        return jsonify({"error": "Database not available"}), 503
    
    try:
        report = {
            "generated": datetime.now().isoformat(),
            "statistics": db.get_statistics(),
            "accuracy": db.get_feedback_accuracy(),
            "false_positives": db.get_false_positives(limit=50),
            "false_negatives": db.get_false_negatives(limit=50),
            "time_series": db.get_time_series_data(days=90)
        }
        return jsonify(report)
    except Exception as e:
        logger.error(f"Report generation error: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print(f"Server starting on http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    app.run(debug=Config.FLASK_DEBUG, host=Config.FLASK_HOST, port=Config.FLASK_PORT, use_reloader=False)
