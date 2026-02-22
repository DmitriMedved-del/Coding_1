import telebot
from telebot import types
import os
import sys
import subprocess
import threading
import time
import requests

# ============== ВАШ ТОКЕН ==============
TOKEN = '8300442204:AAHamCEwTtRuTV9uklap3Ns68ttoYXPlfyM'  # Замените на свой!
# =======================================

# Проверка токена
if TOKEN == '7084334357:AAEqLpAlqOG-0SZnS2pSlVq8s-HUHDa6iws':
    print("=" * 60)
    print("❌ ОШИБКА: Используется пример токена!")
    print("=" * 60)
    sys.exit(1)

# Инициализация бота
try:
    bot = telebot.TeleBot(TOKEN)
    bot_info = bot.get_me()
    print("=" * 60)
    print("✅ БОТ УСПЕШНО ЗАПУЩЕН!")
    print("=" * 60)
    print(f"🤖 Имя бота: @{bot_info.username}")
    print("=" * 60)
except Exception as e:
    print(f"❌ Ошибка авторизации: {e}")
    sys.exit(1)


# Запускаем веб-сервер в отдельном потоке
def run_web_server():
    try:
        from web_app import app
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
    except Exception as e:
        print(f"❌ Ошибка запуска веб-сервера: {e}")


web_thread = threading.Thread(target=run_web_server, daemon=True)
web_thread.start()
print("✅ Веб-сервер запущен на http://127.0.0.1:5000")

# Получаем публичный URL через ngrok или подобный сервис
# Для теста используем локальный URL
WEB_APP_URL = "https://maincraft.dima.1914.com/"  # Замените на реальный URL


@bot.message_handler(commands=['start'])
def start(message):
    """Обработчик команды /start"""
    try:
        # Создаем клавиатуру с Web App кнопкой
        markup = types.InlineKeyboardMarkup()

        # Кнопка для открытия Web App
        web_app_button = types.InlineKeyboardButton(
            text="🎮 Играть в Minecraft 2D",
            web_app=types.WebAppInfo(url=WEB_APP_URL)
        )
        markup.add(web_app_button)

        # Добавляем обычные кнопки
        markup.add(
            types.InlineKeyboardButton("ℹ️ О боте", callback_data="about"),
            types.InlineKeyboardButton("🔄 Помощь", callback_data="help")
        )

        welcome_text = (
            "👋 **Добро пожаловать в Minecraft 2D с Steve!**\n\n"
            "🎮 **Нажми кнопку ниже, чтобы открыть игру прямо в Telegram!**\n\n"
            "**Возможности:**\n"
            "• Управляй Стивом\n"
            "• Добывай ресурсы\n"
            "• Исследуй мир\n"
            "• Собирай редкие руды\n\n"
            "⚠️ Игра работает прямо в Telegram!"
        )

        bot.send_message(
            message.chat.id,
            welcome_text,
            reply_markup=markup,
            parse_mode='Markdown'
        )

        print(f"✅ Пользователь {message.chat.id} запустил бота")

    except Exception as e:
        print(f"❌ Ошибка в start: {e}")


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    """Обработка нажатий на инлайн кнопки"""
    try:
        if call.data == "about":
            about_text = (
                "🤖 **Minecraft 2D с Steve**\n\n"
                "**Версия:** 4.0\n"
                "**Тип:** Telegram Mini App\n\n"
                "**Особенности:**\n"
                "• Интерактивная игра в Telegram\n"
                "• Управление через Web App\n"
                "• Реальное время\n"
                "• Сохранение прогресса\n\n"
                "**Разработчик:** Ваше имя\n"
                "**GitHub:** github.com/yourusername"
            )
            bot.send_message(call.message.chat.id, about_text, parse_mode='Markdown')

        elif call.data == "help":
            help_text = (
                "📚 **Как играть:**\n\n"
                "1️⃣ Нажми **'Играть в Minecraft 2D'**\n"
                "2️⃣ Игра откроется прямо в Telegram\n"
                "3️⃣ Управляй Стивом кнопками:\n"
                "   • ⬆️⬇️⬅️➡️ - движение\n"
                "   • ⛏️ - копать\n"
                "   • 🔄 - обновить\n\n"
                "4️⃣ Собирай ресурсы:\n"
                "   • ⬛ Уголь\n"
                "   • ⬜ Железо\n"
                "   • 🟨 Золото\n"
                "   • 🔷 Алмазы\n\n"
                "Приятной игры!"
            )
            bot.send_message(call.message.chat.id, help_text, parse_mode='Markdown')

        bot.answer_callback_query(call.id)

    except Exception as e:
        print(f"❌ Ошибка в callback: {e}")


@bot.message_handler(func=lambda message: True)
def handle_all(message):
    """Обработка всех остальных сообщений"""
    bot.send_message(
        message.chat.id,
        "❓ Используйте кнопку 'Играть в Minecraft 2D' или напишите /start",
        parse_mode='Markdown'
    )


# ============== ЗАПУСК ==============
if __name__ == "__main__":
    print("=" * 60)
    print("🚀 MINECRAFT 2D TELEGRAM APP v4.0")
    print("=" * 60)
    print(f"✅ Бот авторизован: @{bot_info.username}")
    print(f"✅ Веб-сервер: http://127.0.0.1:5000")
    print("=" * 60)
    print("📱 Для публичного доступа используйте ngrok:")
    print("ngrok http 5000")
    print("=" * 60)
    print("⚠️ Для остановки нажмите Ctrl+C")
    print("=" * 60)

    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")