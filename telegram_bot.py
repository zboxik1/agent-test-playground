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

class EnvironmentVariableError(Exception):
    """Исключение для переменных окружения."""
    pass

def get_environment_variable(var_name: str) -> str:
    """Получить переменную окружения."""
    var = os.environ.get(var_name)
    if not var:
        raise EnvironmentVariableError(f'{var_name} is not set. Please set this variable in your environment. You can do this by running the command "export {var_name}=your_value" in your terminal.')
    return var

TOKEN = get_environment_variable('TELEGRAM_BOT_TOKEN')
API_URL = get_environment_variable('API_URL')
PAYMENT_PROVIDER = get_environment_variable('PAYMENT_PROVIDER')

SUCCESS_STATUS_CODE = 200
PAYMENT_SUCCEEDED_STATUS = 'succeeded'
CONNECTION_TIMEOUT = 10

def start(update: Update, context: CallbackContext) -> None:
    """Отправить сообщение при команде /start."""
    try:
        if update.effective_user and update.effective_chat:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Привет! Я бот для общения с нейронкой.')
        else:
            logging.error('Effective user or chat is None')
    except TelegramError as e:
        logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')

def help_command(update: Update, context: CallbackContext) -> None:
    """Отправить сообщение при команде /help."""
    try:
        if update.effective_user and update.effective_chat:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Чтобы задать вопрос, просто напишите его в чат.')
        else:
            logging.error('Effective user or chat is None')
    except TelegramError as e:
        logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')

def ask_question(update: Update, context: CallbackContext) -> None:
    """Отправить сообщение при вопросе пользователя."""
    if update.effective_user and update.effective_chat:
        user_id = update.effective_user.id
        question = update.message.text.strip()
        if not question:
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Пожалуйста, введите вопрос.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
            return
        try:
            response = requests.post(API_URL, json={'question': question}, timeout=CONNECTION_TIMEOUT)
            response.raise_for_status()
            try:
                answer = response.json()['answer']
                try:
                    context.bot.send_message(chat_id=update.effective_chat.id, text=answer)
                except TelegramError as e:
                    logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
            except (json.JSONDecodeError, KeyError) as e:
                logging.error(f'Error parsing response: {e}. Please check the API response and try again.')
                try:
                    context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке ответа.')
                except TelegramError as e:
                    logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
        except requests.RequestException as e:
            logging.error(f'Error sending request: {e}. Please check your internet connection and try again.')
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при отправке запроса.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
    else:
        logging.error('Effective user or chat is None')

def payment_callback(update: Update, context: CallbackContext) -> None:
    """Обработать callback платежа."""
    if update.effective_user and update.effective_chat:
        user_id = update.effective_user.id
        payment_id = update.message.text.strip()
        if not payment_id.isdigit():
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Недопустимый идентификатор платежа.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
            return
        try:
            payment_provider_url = f'https://{PAYMENT_PROVIDER}/api/v3/payments/{payment_id}'
            response = requests.get(payment_provider_url, timeout=CONNECTION_TIMEOUT)
            response.raise_for_status()
            try:
                payment_status = response.json()['status']
                if payment_status == PAYMENT_SUCCEEDED_STATUS:
                    # Update user subscription
                    try:
                        context.bot.send_message(chat_id=update.effective_chat.id, text='Платеж успешно обработан.')
                    except TelegramError as e:
                        logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
                else:
                    try:
                        context.bot.send_message(chat_id=update.effective_chat.id, text='Платеж не был успешно обработан.')
                    except TelegramError as e:
                        logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
            except (json.JSONDecodeError, KeyError) as e:
                logging.error(f'Error parsing response: {e}. Please check the API response and try again.')
                try:
                    context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке ответа.')
                except TelegramError as e:
                    logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
        except requests.RequestException as e:
            logging.error(f'Error sending request: {e}. Please check your internet connection and try again.')
            try:
                context.bot.send_message(chat_id=update.effective_chat.id, text='Ошибка при обработке платежа.')
            except TelegramError as e:
                logging.error(f'Error sending message: {e}. Please check your internet connection and try again.')
    else:
        logging.error('Effective user or chat is None')

def main() -> None:
    """Запустить бота."""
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
        logging.error(f'Error starting bot: {e}. Please check the bot configuration and try again.')

if __name__ == '__main__':
    try:
        main()
    except EnvironmentVariableError as e:
        logging.error(e)