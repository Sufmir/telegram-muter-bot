from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.enums.chat_member_status import ChatMemberStatus
from aiogram.filters import Command
from aiogram.utils.formatting import Bold
from aiogram.exceptions import TelegramBadRequest
from aiogram import types
from aiogram.enums import ChatType
from aiogram.utils.markdown import hcode

from datetime import timedelta, datetime
import asyncio
import re
import logging

BOT_TOKEN = "8467092213:AAGiJ4aEfTdsYbGOKIfUAvSqyJthNHQrJrk"
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ⏳ Vaqtni parse qilish uchun yordamchi funksiya
def parse_duration(text: str) -> int | None:
    match = re.match(r"(\d+)([smhd])", text)
    if not match:
        return None
    value, unit = int(match.group(1)), match.group(2)
    if unit == "s":
        return value
    elif unit == "m":
        return value * 60
    elif unit == "h":
        return value * 60 * 60
    elif unit == "d":
        return value * 60 * 60 * 24


# 🧾 /mute komandasi
@dp.message(Command("mute"))
async def mute_user(message: Message):
    if message.chat.type not in [ChatType.GROUP, ChatType.SUPERGROUP]:
        await message.answer("Bu komanda faqat guruhlarda ishlaydi.")
        return

    if not message.reply_to_message:
        await message.answer("Iltimos, foydalanuvchiga reply qilib yozing.")
        return

    member = await bot.get_chat_member(message.chat.id, message.reply_to_message.from_user.id)
    if member.status in ["administrator", "creator"]:
        await message.answer("⚠️ Admin yoki egani mute qilib bo'lmaydi.")
        return

    args = message.text.split()
    duration_seconds = None
    if len(args) > 1:
        duration_seconds = parse_duration(args[1])
        if duration_seconds is None:
            await message.answer("⏱ Noto‘g‘ri format. Masalan: /mute 5m, /mute 120s")
            return

    try:
        if duration_seconds:
            until_date = datetime.now() + timedelta(seconds=duration_seconds)
            await bot.restrict_chat_member(
                chat_id=message.chat.id,
                user_id=message.reply_to_message.from_user.id,
                permissions=types.ChatPermissions(can_send_messages=False),
                until_date=until_date
            )
            await message.answer(f"🔇 {message.reply_to_message.from_user.full_name} {args[1]} muddatga mute qilindi.")
        else:
            await bot.restrict_chat_member(
                chat_id=message.chat.id,
                user_id=message.reply_to_message.from_user.id,
                permissions=types.ChatPermissions(can_send_messages=False)
            )
            await message.answer(f"🔇 {message.reply_to_message.from_user.full_name} muvoffaqiyatli mute qilindi.🔇")
    except TelegramBadRequest as e:
        await message.answer(f"Xatolik: {e.message}")


# 🔓 /unmute komandasi
@dp.message(Command("unmute"))
async def unmute_user(message: Message):
    if message.chat.type not in [ChatType.GROUP, ChatType.SUPERGROUP]:
        await message.answer("Bu komanda faqat guruhda ishlaydi.")
        return

    if not message.reply_to_message:
        await message.answer("Iltimos, foydalanuvchiga reply qiling.")
        return

    try:
        await bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=message.reply_to_message.from_user.id,
            permissions=types.ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
                can_invite_users=True,
                can_pin_messages=True
            )
        )
        await message.answer(f"✅ {message.reply_to_message.from_user.full_name} endi yoza olishi mumkin😊")
    except TelegramBadRequest as e:
        await message.answer(f"Xatolik: {e.message}")


# 🔄 Botni ishga tushirish
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(dp.start_polling(bot))
