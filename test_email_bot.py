import unittest
from unittest.mock import patch, MagicMock
from email_bot import check_email, bot, EMAIL, PASSWORD, IMAP_SERVER, IMAP_PORT, TOKEN

class TestEmailBot(unittest.TestCase):

    @patch('imaplib.IMAP4_SSL')
    def test_check_email_connection(self, mock_imap):
        check_email()
        mock_imap.assert_called_once_with(IMAP_SERVER)

    @patch('imaplib.IMAP4_SSL')
    def test_check_email_login(self, mock_imap):
        check_email()
        mock_imap.return_value.login.assert_called_once_with(EMAIL, PASSWORD)

    @patch('imaplib.IMAP4_SSL')
    def test_check_email_select_inbox(self, mock_imap):
        check_email()
        mock_imap.return_value.select.assert_called_once_with('inbox')

    @patch('imaplib.IMAP4_SSL')
    def test_check_email_search(self, mock_imap):
        check_email()
        mock_imap.return_value.search.assert_called_once_with(None, '(UNSEEN SUBJECT "итмо" NOT IN:SPAM)')

    @patch('imaplib.IMAP4_SSL')
    def test_check_email_fetch(self, mock_imap):
        mock_imap.return_value.search.return_value = (None, [b'1'])
        check_email()
        mock_imap.return_value.fetch.assert_called_once_with(b'1', '(RFC822)')

    @patch('email.message_from_bytes')
    @patch('imaplib.IMAP4_SSL')
    def test_check_email_parse_message(self, mock_imap, mock_message_from_bytes):
        mock_imap.return_value.search.return_value = (None, [b'1'])
        mock_imap.return_value.fetch.return_value = (None, [MagicMock()])
        check_email()
        mock_message_from_bytes.assert_called_once()

    @patch('telebot.TeleBot')
    @patch('email.message_from_bytes')
    @patch('imaplib.IMAP4_SSL')
    def test_check_email_send_message(self, mock_imap, mock_message_from_bytes, mock_telebot):
        mock_imap.return_value.search.return_value = (None, [b'1'])
        mock_imap.return_value.fetch.return_value = (None, [MagicMock()])
        mock_message = MagicMock()
        mock_message.get_payload.return_value.decode.return_value = 'итмо'
        mock_message_from_bytes.return_value = mock_message
        check_email()
        mock_telebot.return_value.send_message.assert_called_once()

    @patch('imaplib.IMAP4_SSL')
    def test_check_email_close_connection(self, mock_imap):
        check_email()
        mock_imap.return_value.close.assert_called_once()
        mock_imap.return_value.logout.assert_called_once()

if __name__ == '__main__':
    unittest.main()