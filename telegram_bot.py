import logging
import os
import json
from telegram import Update, ForceReply
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from telegram.error import TelegramError
import requests

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    level=logging.INFO)

TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
if not TOKEN:
    logging.error('TELEGRAM_BOT_TOKEN is not set')
    exit(1)

API_URL = os.environ.get('API_URL')
if not API_URL:
    logging.error('API_URL is not set')
    exit(1)

PAYMENT_PROVIDER = os.environ.get('PAYMENT_PROVIDER')
if not PAYMENT_PROVIDER:
    logging.error('PAYMENT_PROVIDER is not set')
    exit(1)

SUCCESS_STATUS_CODE = 200
PAYMENT_SUCCEEDED_STATUS = 'succeeded'

def start(update: Update, context: CallbackContext):
    """Send a message when the command /start is issued."""
    try:
        context.bot.send_message(chat_id=update.effective_chat.id, text='Привет! Я бот для общения с нейронкой.')
    except TelegramError as e:
        logging.error(f'Error sending message: {e}')

def help_command(update: Update, context: CallbackContext):
    """Send a message when the command /help is issued."""
    try:
        context.bot.send_message(chat_id=update.effective_chat.id, text='Чтобы задать вопрос, просто напишите его в чат.')
    except TelegramError as e:
        logging.error(f'Error sending message: {e}')

def ask_question(update: Update, context: CallbackContext):
    """Send a message when a user asks a question."""
    user_id = update.effective_user.id
    question = update.message.text.strip()
    if not question:
        try:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Пожалуйста, введите вопрос.')
        except TelegramError as e:
            logging.error(f'Error sending message: {e}')
        return
    try:
        response = requests.post(API_URL, json={'question': question}, timeout=10)
        response.raise_for_status()
        try:
            answer = response.json()['answer']
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text=answer)
            except TelegramError as e:
                logging.error(f'Error sending message: {e}')
        except (json.JSONDecodeError, KeyError) as e:
            logging.error(f'Error parsing response: {e}')
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке ответа.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}')
    except (requests.RequestException, ConnectionError) as e:
        logging.error(f'Error sending request: {e}')
        try:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при отправке запроса.')
        except TelegramError as e:
            logging.error(f'Error sending message: {e}')

def payment_callback(update: Update, context: CallbackContext):
    """Handle payment callback."""
    user_id = update.effective_user.id
    payment_id = update.message.text.strip()
    if not payment_id.isdigit():
        try:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Недопустимый идентификатор платежа.')
        except TelegramError as e:
            logging.error(f'Error sending message: {e}')
        return
    try:
        payment_provider_url = f'https://yookassa.ru/api/v3/payments/{payment_id}'
        response = requests.get(payment_provider_url, timeout=10)
        response.raise_for_status()
        try:
            payment_status = response.json()['status']
            if payment_status == PAYMENT_SUCCEEDED_STATUS:
                # Update user subscription
                try:
                    context.bot.send_message(chat_id=update.effective_chat.id, text='Платеж успешно обработан.')
                except TelegramError as e:
                    logging.error(f'Error sending message: {e}')
            else:
                try:
                    context.bot.send_message(chat_id=update.effective_chat.id, text='Платеж не был успешно обработан.')
                except TelegramError as e:
                    logging.error(f'Error sending message: {e}')
        except (json.JSONDecodeError, KeyError) as e:
            logging.error(f'Error parsing response: {e}')
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке ответа.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}')
    except (requests.RequestException, ConnectionError) as e:
        logging.error(f'Error sending request: {e}')
        try:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке платежа.')
        except TelegramError as e:
            logging.error(f'Error sending message: {e}')

def main():
    """Start the bot."""
    updater = Updater(TOKEN, use_context=True)

    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("help", help_command))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, ask_question))
    dp.add_handler(MessageHandler(Filters.regex(r'^\d+$'), payment_callback))

    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()