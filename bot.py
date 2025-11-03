from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
import asyncio
import os

# ---------- Настройки ----------
TOKEN = "6942293925:AAFSrgmNFA9j042igwvEdxTPV3hKqh6zH7E"
MANAGER_CHAT_ID = -5066611949  # ID группы менеджеров
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # можно задать переменную окружения для вебхука

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

user_data = {}

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "👋 Добрый день!\n"
        "Я — бот юридической фирмы <b>BRACE</b>.\n\n"
        "Пожалуйста, кратко опишите вашу ситуацию."
    )
    user_data[message.from_user.id] = {"step": 1}

@dp.message()
async def handle_message(message: types.Message):
    uid = message.from_user.id
    data = user_data.get(uid, {})
    step = data.get("step", 1)

    if step == 1:
        data["situation"] = message.text
        await message.answer("Пожалуйста, представьтесь и укажите название компании (если обращаетесь от юр. лица).")
        data["step"] = 2

    elif step == 2:
        data["name"] = message.text
        await message.answer("Укажите, пожалуйста, ваш номер телефона 📞")
        data["step"] = 3

    elif step == 3:
        data["phone"] = message.text
        await message.answer("Укажите ваш e-mail 📧")
        data["step"] = 4

    elif step == 4:
        data["email"] = message.text
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="✅ Да, я согласен(а)")]],
            resize_keyboard=True
        )
        await message.answer(
            "Для продолжения подтвердите согласие на обработку персональных данных.\n"
            "Политика конфиденциальности: https://brace-lf.com/privacy-policy",
            reply_markup=kb
        )
        data["step"] = 5

    elif step == 5 and "соглас" in message.text.lower():
        await message.answer(
            "Благодарим за обращение в юридическую фирму <b>BRACE</b>.\n"
            "Ваш запрос передан юристам, и мы свяжемся с вами в ближайшее время.",
            reply_markup=types.ReplyKeyboardRemove()
        )
        text = (
            f"📩 <b>Новое обращение через бота BRACE:</b>\n\n"
            f"💬 <b>Сообщение:</b> {data.get('situation')}\n"
            f"👤 <b>Имя:</b> {data.get('name')}\n"
            f"🏢 <b>Компания:</b> —\n"
            f"📞 <b>Телефон:</b> {data.get('phone')}\n"
            f"📧 <b>Email:</b> {data.get('email')}"
        )
        await bot.send_message(MANAGER_CHAT_ID, text)
        user_data.pop(uid, None)

    user_data[uid] = data

# ---------- Запуск ----------
async def main():
    if WEBHOOK_URL:
        # ---- режим webhook ----
        await bot.set_webhook(WEBHOOK_URL)
        print(f"🌐 Bot started in WEBHOOK mode: {WEBHOOK_URL}")
        await asyncio.Event().wait()  # держим процесс активным
    else:
        # ---- режим polling ----
        await bot.delete_webhook(drop_pending_updates=True)
        print("💻 Bot started in POLLING mode (локально)")
        await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
