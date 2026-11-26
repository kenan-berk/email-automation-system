import email
import imaplib
import logging
import os
import re
from datetime import datetime
from email.header import decode_header
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

CATEGORIES = {
    "documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".txt", ".csv"},
    "images": {".jpg", ".jpeg", ".png", ".gif", ".webp"},
    "archives": {".zip", ".rar", ".tar", ".gz", ".7z"},
}


def sanitize_filename(filename: str) -> str:
    """Dosya adındaki geçersiz karakterleri temizler."""
    cleaned = re.sub(r'[<>:"/\\|?*]', "_", filename).strip()
    return cleaned or "unnamed_attachment"


def classify_attachment(filename: str) -> str:
    """Uzantıya göre ek dosyanın kategorisini belirler."""
    ext = Path(filename).suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "others"


def decode_mime_words(text: str) -> str:
    parts = decode_header(text)
    decoded = []
    for part, encoding in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(encoding or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return "".join(decoded)


def archive_attachments(
    imap_host: str,
    email_user: str,
    email_pass: str,
    output_dir: str = "archive",
    limit: int = 10,
) -> int:
    """Gelen kutusundaki en son 'limit' adet e-postayı tarar ve ekleri arşivler."""
    saved_count = 0
    date_folder = datetime.now().strftime("%Y-%m")

    logging.info("IMAP sunucusuna bağlanılıyor: %s", imap_host)
    with imaplib.IMAP4_SSL(imap_host) as mail:
        mail.login(email_user, email_pass)
        mail.select("INBOX")
        _, messages = mail.search(None, "ALL")

        msg_ids = messages[0].split()
        latest_ids = msg_ids[-limit:]  # Sadece en son 10 e-posta
        logging.info("Son %d e-posta taranıyor...", len(latest_ids))

        for msg_id in reversed(latest_ids):
            _, msg_data = mail.fetch(msg_id, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])

            for part in msg.walk():
                if part.get_content_disposition() != "attachment":
                    continue

                raw_name = part.get_filename()
                if not raw_name:
                    continue

                filename = sanitize_filename(decode_mime_words(raw_name))
                category = classify_attachment(filename)
                target_dir = Path(output_dir) / date_folder / category
                target_dir.mkdir(parents=True, exist_ok=True)

                file_path = target_dir / filename
                file_path.write_bytes(part.get_payload(decode=True))
                logging.info("Arşivlendi: %s", file_path)
                saved_count += 1

    return saved_count


if __name__ == "__main__":
    host = os.getenv("IMAP_HOST", "imap.gmail.com")
    user = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")

    if not user or not password:
        logging.warning("EMAIL_USER ve EMAIL_PASS ortam değişkenleri tanımlı değil.")
    else:
        total = archive_attachments(host, user, password, limit=10)
        logging.info("İşlem tamamlandı. Toplam %d ek başarıyla arşivlendi.", total)
