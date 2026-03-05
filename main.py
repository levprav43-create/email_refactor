import email
import imaplib
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class EmailClient:
    def __init__(
        self,
        smtp_server: str,
        imap_server: str,
        login: str,
        password: str,
        port: int = 587
    ):
        self.smtp_server = smtp_server
        self.imap_server = imap_server
        self.login = login
        self.password = password
        self.port = port

    def send_email(
        self,
        recipients: list,
        subject: str,
        message: str,
        from_name: str = None
    ) -> bool:
        msg = MIMEMultipart()
        sender = from_name if from_name else self.login
        msg['From'] = sender
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))

        try:
            with smtplib.SMTP(self.smtp_server, self.port) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(self.login, self.password)
                server.sendmail(self.login, recipients, msg.as_string())
            return True
        except Exception as error:
            print(f"Error sending email: {error}")
            return False

    def receive_emails(self, subject_filter: str = None) -> list:
        result = []
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.login, self.password)
            mail.select("inbox")

            search_criterion = f'(HEADER Subject "{subject_filter}")' if subject_filter else 'ALL'
            status, data = mail.uid('search', None, search_criterion)

            if data[0]:
                email_ids = data[0].split()
                for email_id in email_ids[-5:]:
                    status, msg_data = mail.uid('fetch', email_id, '(RFC822)')
                    raw_email = msg_data[0][1]
                    email_message = email.message_from_bytes(raw_email)
                    result.append({
                        'from': email_message['from'],
                        'subject': email_message['subject'],
                        'date': email_message['date']
                    })

            mail.logout()
        except Exception as error:
            print(f"Error receiving emails: {error}")
        return result


if __name__ == '__main__':
    client = EmailClient(
        smtp_server='smtp.gmail.com',
        imap_server='imap.gmail.com',
        login='your_email@gmail.com',
        password='your_app_password'
    )