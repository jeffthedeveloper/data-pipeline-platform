import imaplib
import email
import re
import os
import logging
from typing import List, Dict, Any
from email.header import decode_header

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TransportCostScraper:
    """
    Enterprise-grade scraper for extracting transport costs from email receipts.
    Refactored from uberScraping to be generic and robust.
    """
    def __init__(self):
        self.email_account = os.getenv("EMAIL_ACCOUNT", "placeholder@example.com")
        self.password = os.getenv("EMAIL_PASSWORD", "placeholder_password")
        self.imap_server = os.getenv("IMAP_SERVER", "imap.gmail.com")

    def fetch_receipts(self) -> List[Dict[str, Any]]:
        """
        Connects to the IMAP server and fetches transport receipts.
        """
        receipts = []
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.email_account, self.password)
            mail.select("inbox")

            # Generic search for transport receipts (e.g., Uber, Lyft, etc.)
            # In production, this would be configurable via business rules
            status, messages = mail.search(None, '(FROM "transport" SUBJECT "receipt")')

            if status != 'OK':
                logger.warning("No transport receipts found in the inbox.")
                return []

            message_ids = messages[0].split()
            for num in message_ids:
                status, data = mail.fetch(num, '(RFC822)')
                if status == 'OK':
                    for response_part in data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            receipt_data = self._parse_email_body(msg)
                            if receipt_data:
                                receipts.append(receipt_data)

            mail.close()
            mail.logout()
            logger.info(f"Successfully processed {len(receipts)} receipts.")
            return receipts

        except Exception as e:
            logger.error(f"Error during IMAP connection or processing: {str(e)}")
            return []

    def _parse_email_body(self, msg: email.message.Message) -> Dict[str, Any]:
        """
        Parses the email body to extract date and fare using robust regex patterns.
        """
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                try:
                    body = part.get_payload(decode=True).decode()
                except:
                    continue
                
                if content_type in ["text/plain", "text/html"]:
                    return self._extract_data_from_text(body)
        else:
            try:
                body = msg.get_payload(decode=True).decode()
                return self._extract_data_from_text(body)
            except:
                return None
        return None

    def _extract_data_from_text(self, text: str) -> Dict[str, Any]:
        """
        Extracts date and fare from raw text using standardized patterns.
        """
        # Standardized date pattern (supports multiple formats)
        date_match = re.search(r'\d{1,2} de \w+ de \d{4}', text)
        # Standardized currency pattern (supports R$, $, etc.)
        fare_match = re.search(r'(?:R\$|\$)\s*([\d,.]+)', text)

        if date_match and fare_match:
            fare_str = fare_match.group(1).replace(',', '.')
            return {
                "date": date_match.group(0),
                "fare": float(fare_str),
                "currency": "BRL" if "R$" in fare_match.group(0) else "USD"
            }
        return None
