import unittest
from unittest.mock import patch, MagicMock
from telegram_bot import start, help_command, ask_question, payment_callback

class TestTelegramBot(unittest.TestCase):

    @patch('telegram_bot.context.bot.send_message')
    def test_start(self, mock_send_message):
        update = MagicMock()
        context = MagicMock()
        start(update, context)
        mock_send_message.assert_called_once_with(chat_id=update.effective_chat.id, text='Привет! Я бот для общения с нейронкой.')

    @patch('telegram_bot.context.bot.send_message')
    def test_help_command(self, mock_send_message):
        update = MagicMock()
        context = MagicMock()
        help_command(update, context)
        mock_send_message.assert_called_once_with(chat_id=update.effective_chat.id, text='Чтобы задать вопрос, просто напишите его в чат.')

    @patch('telegram_bot.requests.post')
    @patch('telegram_bot.context.bot.send_message')
    def test_ask_question_success(self, mock_send_message, mock_post):
        update = MagicMock()
        context = MagicMock()
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {'answer': 'Ответ на вопрос'}
        ask_question(update, context)
        mock_send_message.assert_called_once_with(chat_id=update.effective_chat.id, text='Ответ на вопрос')

    @patch('telegram_bot.requests.post')
    @patch('telegram_bot.context.bot.send_message')
    def test_ask_question_failure(self, mock_send_message, mock_post):
        update = MagicMock()
        context = MagicMock()
        mock_post.return_value.status_code = 500
        ask_question(update, context)
        mock_send_message.assert_called_once_with(chat_id=update.effective_chat.id, text='Ошибка при отправке запроса.')

    @patch('telegram_bot.requests.get')
    @patch('telegram_bot.context.bot.send_message')
    def test_payment_callback_success(self, mock_send_message, mock_get):
        update = MagicMock()
        context = MagicMock()
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'status': 'succeeded'}
        payment_callback(update, context)
        mock_send_message.assert_called_once_with(chat_id=update.effective_chat.id, text='Платеж успешно обработан.')

    @patch('telegram_bot.requests.get')
    @patch('telegram_bot.context.bot.send_message')
    def test_payment_callback_failure(self, mock_send_message, mock_get):
        update = MagicMock()
        context = MagicMock()
        mock_get.return_value.status_code = 500
        payment_callback(update, context)
        mock_send_message.assert_called_once_with(chat_id=update.effective_chat.id, text='Ошибка при обработке платежа.')

if __name__ == '__main__':
    unittest.main()