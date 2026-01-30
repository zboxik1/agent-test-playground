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
API_URL = 'https://api.qwen.com/v1/ask'
PAYMENT_PROVIDER = 'yookassa'
SUCCESS_STATUS_CODE = 200
PAYMENT_SUCCEEDED_STATUS = 'succeeded'

def start(update: Update, context: CallbackContext):
    """Send a message when the command /start is issued."""
    context.bot.send_message(chat_id=update.effective_chat.id, text='Привет! Я бот для общения с нейронкой.')

def help_command(update: Update, context: CallbackContext):
    """Send a message when the command /help is issued."""
    context.bot.send_message(chat_id=update.effective_chat.id, text='Чтобы задать вопрос, просто напишите его в чат.')

def ask_question(update: Update, context: CallbackContext):
    """Send a message when a user asks a question."""
    user_id = update.effective_user.id
    question = update.message.text.strip()
    if not question:
        context.bot.send_message(chat_id=update.effective_chat.id, text='Пожалуйста, введите вопрос.')
        return
    try:
        response = requests.post(API_URL, json={'question': question}, timeout=10)
        response.raise_for_status()
        answer = response.json()['answer']
        context.bot.send_message(chat_id=update.effective_chat.id, text=answer)
    except requests.RequestException as e:
        logging.error(f'Error sending request: {e}')
        context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при отправке запроса.')

def payment_callback(update: Update, context: CallbackContext):
    """Handle payment callback."""
    user_id = update.effective_user.id
    payment_id = update.message.text.strip()
    if not payment_id.isdigit():
        context.bot.send_message(chat_id=update.effective_chat.id, text='Недопустимый идентификатор платежа.')
        return
    try:
        payment_provider_url = f'https://yookassa.ru/api/v3/payments/{payment_id}'
        response = requests.get(payment_provider_url, timeout=10)
        response.raise_for_status()
        payment_status = response.json()['status']
        if payment_status == PAYMENT_SUCCEEDED_STATUS:
            # Update user subscription
            context.bot.send_message(chat_id=update.effective_chat.id, text='Платеж успешно обработан.')
        else:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Платеж не был успешно обработан.')
    except requests.RequestException as e:
        logging.error(f'Error sending request: {e}')
        context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке платежа.')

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