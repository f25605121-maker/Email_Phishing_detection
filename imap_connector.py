import imaplib
import email
from email.header import decode_header
import datetime

def connect_imap(server, user_email, password):
    """
    Connects to the IMAP server.
    """
    try:
        # Create an IMAP4 class with SSL 
        mail = imaplib.IMAP4_SSL(server)
        # Authenticate
        mail.login(user_email, password)
        return mail, None
    except Exception as e:
        return None, str(e)

def get_email_body(msg):
    """
    Extracts the plain text body from the email message.
    """
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition"))
            
            if "attachment" not in content_disposition:
                if content_type == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode()
                        break  # Found plain text, use it
                    except Exception:
                        pass
                elif content_type == "text/html" and not body:
                    # Use HTML as fallback if no plain text found
                    try:
                        body = part.get_payload(decode=True).decode()
                    except Exception:
                        pass
    else:
        try:
            body = msg.get_payload(decode=True).decode()
        except Exception:
            pass
            
    return body

def fetch_recent_emails(mail, limit=10):
    """
    Fetches the most recent 'limit' emails from the Inbox.
    """
    email_list = []
    
    try:
        mail.select("inbox")
        
        # Search for all emails
        status, messages = mail.search(None, "ALL")
        if status != "OK":
            return []
            
        # Get the list of email IDs
        email_ids = messages[0].split()
        
        # Get the latest 'limit' emails (start from the end)
        start = max(0, len(email_ids) - limit)
        recent_ids = email_ids[start:]
        
        for e_id in reversed(recent_ids):
            try:
                # Fetch the email by ID
                _, msg_data = mail.fetch(e_id, "(RFC822)")
                
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        
                        # Decode Subject
                        subject, encoding = decode_header(msg["Subject"])[0]
                        if isinstance(subject, bytes):
                            subject = subject.decode(encoding if encoding else "utf-8")
                            
                        # Decode Sender
                        sender = msg.get("From")
                        
                        # Get Date
                        date_str = msg.get("Date")
                        
                        # Get Body
                        body = get_email_body(msg)
                        
                        # Clean body preview
                        body_preview = " ".join(body.split()[:50])
                        
                        email_list.append({
                            "id": e_id.decode(),
                            "subject": subject,
                            "sender": sender,
                            "date": date_str,
                            "body": body,  # Full body for analysis
                            "preview": body_preview # Preview for UI
                        })
            except Exception as e:
                print(f"Error parsing email {e_id}: {e}")
                continue
                
        return email_list
        
    except Exception as e:
        print(f"Error fetching emails: {e}")
        return []
        
    finally:
        try:
            # We don't close the connection here, we let the caller do it or it closes on scope exit
            pass
        except:
            pass
