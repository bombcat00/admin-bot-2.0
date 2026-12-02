import re

bot = telebot.TeleBot("token")


def try_ban_user(chat_id, user_id, message):
    """Пытается забанить user_id в chat_id. Возвращает True при успехе."""

    try:
        bot_member = bot.get_chat_member(chat_id, bot.get_me().id)
        if bot_member.status not in ("administrator", "creator"):
            bot.reply_to(message, "Бот не админ — бан невозможен.")
            return False
    except Exception:
        bot.reply_to(message, "Не удалось проверить права бота.")
        return False

    try:
        user_status = bot.get_chat_member(chat_id, user_id).status
    except Exception:
        bot.reply_to(message, "Не удалось получить статус пользователя.")
        return False

    if user_status in ("administrator", "creator"):
        bot.reply_to(message, "Невозможно забанить администратора.")
        return False

    try:
        bot.ban_chat_member(chat_id, user_id)
        return True
    except Exception as e:
        bot.reply_to(message, f"Не удалось забанить: {e}")
        return False


@bot.message_handler(commands=["ban"])
def ban_handler(message):

    if not message.reply_to_message:
        bot.reply_to(message, "Ответьте командой /ban на сообщение пользователя.")
        return

    chat_id = message.chat.id
    user_id = message.reply_to_message.from_user.id

    if try_ban_user(chat_id, user_id, message):
        bot.reply_to(message, "Пользователь забанен.")


@bot.message_handler(func=lambda message: True)
def link_ban_handler(message):

    if not message.text:
        return

    if "https://" in message.text:
        if try_ban_user(message.chat.id, message.from_user.id, message):
            bot.reply_to(message, "Ссылка запрещена — пользователь забанен.")


@bot.message_handler(content_types=["new_chat_members"])
def make_some(message):

    if message.new_chat_members:
        new_user_id = message.new_chat_members[0].id
        bot.send_message(message.chat.id, "I accepted a new user!")
        bot.approve_chat_join_request(message.chat.id, new_user_id)


bot.infinity_polling()
