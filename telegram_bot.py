import logging
import os
import json
from telegram import Update, ForceReply
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from telegram.error import TelegramError
import requests
from typing import Optional

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    level=logging.INFO)

TOKEN: Optional[str] = os.environ.get('TELEGRAM_BOT_TOKEN')
if not TOKEN:
    logging.error('TELEGRAM_BOT_TOKEN is not set')
    exit(1)

API_URL: Optional[str] = os.environ.get('API_URL')
if not API_URL:
    logging.error('API_URL is not set')
    exit(1)

PAYMENT_PROVIDER: Optional[str] = os.environ.get('PAYMENT_PROVIDER')
if not PAYMENT_PROVIDER:
    logging.error('PAYMENT_PROVIDER is not set')
    exit(1)

SUCCESS_STATUS_CODE = 200
PAYMENT_SUCCEEDED_STATUS = 'succeeded'

def start(update: Update, context: CallbackContext) -> None:
    """
    Send a message when the command /start is issued.
    """
    try:
        if update.effective_user and update.effective_chat:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Привет! Я бот для общения с нейронкой.')
        else:
            logging.error('Effective user or chat is None')
    except TelegramError as e:
        logging.error(f'Error sending message: {e}')

def help_command(update: Update, context: CallbackContext) -> None:
    """
    Send a message when the command /help is issued.
    """
    try:
        if update.effective_user and update.effective_chat:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Чтобы задать вопрос, просто напишите его в чат.')
        else:
            logging.error('Effective user or chat is None')
    except TelegramError as e:
        logging.error(f'Error sending message: {e}')

def ask_question(update: Update, context: CallbackContext) -> None:
    """
    Send a message when a user asks a question.
    """
    if update.effective_user and update.effective_chat:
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
    else:
        logging.error('Effective user or chat is None')

def payment_callback(update: Update, context: CallbackContext) -> None:
    """
    Handle payment callback.
    """
    if update.effective_user and update.effective_chat:
        user_id = update.effective_user.id
        payment_id = update.message.text.strip()
        if not payment_id.isdigit():
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Недопустимый идентификатор платежа.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}')
            return
        try:
            payment_provider_url = f'https://{PAYMENT_PROVIDER}/api/v3/payments/{payment_id}'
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
    else:
        logging.error('Effective user or chat is None')

def main() -> None:
    """
    Start the bot.
    """
    try:
        updater = Updater(TOKEN, use_context=True)

        dp = updater.dispatcher

        dp.add_handler(CommandHandler("start", start))
        dp.add_handler(CommandHandler("help", help_command))
        dp.add_handler(MessageHandler(Filters.text & ~Filters.command, ask_question))
        dp.add_handler(MessageHandler(Filters.regex(r'^\d+$'), payment_callback))

        updater.start_polling()
        updater.idle()
    except Exception as e:
        logging.error(f'Error starting bot: {e}')

if __name__ == '__main__':
    main()