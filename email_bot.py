import imaplib
import email
import re
import telebot

# Telegram bot token
TOKEN = 'YOUR_TELEGRAM_BOT_TOKEN'

# Email credentials
EMAIL = 'zboxbelov@yandex.ru'
PASSWORD = 'YOUR_EMAIL_PASSWORD'

# IMAP server settings
IMAP_SERVER = 'imap.yandex.ru'
IMAP_PORT = 993

# Create a Telegram bot instance
bot = telebot.TeleBot(TOKEN)

def check_email():
    # Connect to the IMAP server
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL, PASSWORD)
    mail.select('inbox')

    # Search for emails containing 'итмо' and not marked as spam
    status, messages = mail.search(None, '(UNSEEN SUBJECT "итмо" NOT IN:SPAM)')

    # Loop through the messages
    for num in messages[0].split():
        status, msg = mail.fetch(num, '(RFC822)')
        raw_message = msg[0][1]

        # Parse the email message
        message = email.message_from_bytes(raw_message)

        # Check if the email is not a spam
        if not message['Subject'].startswith('=?'):
            # Extract the email body
            body = ''
            if message.is_multipart():
                for part in message.walk():
                    if part.get_content_type() == 'text/plain':
                        body = part.get_payload(decode=True).decode('utf-8')
            else:
                body = message.get_payload(decode=True).decode('utf-8')

            # Check if the email body contains 'итмо'
            if re.search(r'\bитмо\b', body, re.IGNORECASE):
                # Send the email to the Telegram bot
                bot.send_message(CHAT_ID, f'Новое письмо:\n\n{message["Subject"]}\n\n{body}')

    # Close the IMAP connection
    mail.close()
    mail.logout()

# Run the bot
if __name__ == '__main__':
    check_email()
    bot.polling()

Note: Replace `YOUR_TELEGRAM_BOT_TOKEN` with your actual Telegram bot token, `YOUR_EMAIL_PASSWORD` with your actual email password, and `CHAT_ID` with the actual chat ID where you want to receive the emails.

Also, make sure to install the required libraries by running `pip install telebot imaplib email` in your terminal.

This code connects to the IMAP server, searches for emails containing 'итмо' and not marked as spam, parses the email message, extracts the email body, and sends the email to the Telegram bot if it contains 'итмо'. The bot runs indefinitely and checks for new emails every time it's started.