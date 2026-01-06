import os
import asyncio
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile

# Bizning yordamchi modullar
from core import (
    download_video,
    identify_music,
    get_required_channel,
    save_channel,
    download_audio
)
from core import add_user, count_users, get_all_users
from config import ADMIN_ID

router = Router()


# --- 1. FOYDALANUVCHI BUYRUQLARI ---

@router.message(Command("start"))
async def cmd_start(message: Message):
    add_user(message.from_user.id)
    await message.answer(
        f"Assalomu alaykum, {message.from_user.full_name}!\n\n"
        "Men orqali YouTube, TikTok, Instagram va Facebook videolarini yuklashingiz mumkin.\n"
        "Shuningdek, ovozli xabar yuborsangiz, musiqani topib beraman! 🎵"
    )


# --- 2. ADMIN BUYRUQLARI ---

@router.message(Command("stat"))
async def show_stat(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    total = count_users()
    await message.answer(f"📊 **Bot statistikasi:**\n\nJami foydalanuvchilar: {total} ta")


@router.message(Command("admin"))
async def admin_panel(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "🛠 **Admin Panel**\n\n"
        "🔹 `/stat` - Statistika\n"
        "🔹 `/setchannel @username` - Kanalni sozlash\n"
        "🔹 `/reklama` - Reklama yo'riqnomasi"
    )


@router.message(Command("setchannel"))
async def set_channel(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    args = message.text.split()
    if len(args) > 1:
        save_channel(args[1])
        await message.answer(f"✅ Majburiy obuna kanali {args[1]} ga o'zgartirildi.")
    else:
        await message.answer("⚠️ Foydalanish: `/setchannel @kanal_nomi`")


# --- 3. REKLAMA (MAILING) ---

@router.message(Command("reklama"))
async def start_broadcast(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "📣 **Reklama yuborish uchun:**\n\n"
        "1. Xabarni botga yuboring.\n"
        "2. Xabarga **Reply** qilib `/reklama` deb yozing."
    )


@router.message(F.reply_to_message, Command("reklama"))
async def do_broadcast(message: Message, bot: Bot):
    if message.from_user.id != ADMIN_ID:
        return

    users = get_all_users()
    success, failed = 0, 0
    status_msg = await message.answer(f"🚀 Reklama yuborish boshlandi...")

    for user_id in users:
        try:
            await bot.copy_message(
                chat_id=user_id,
                from_chat_id=message.chat.id,
                message_id=message.reply_to_message.message_id
            )
            success += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1

    await status_msg.edit_text(f"✅ Yakunlandi!\n👤 Yetkazildi: {success}\n🚫 Xato: {failed}")


# --- 4. VIDEO VA SHAZAM ---

@router.message(F.voice | F.audio)
async def handle_shazam(message: Message, bot: Bot):
    msg = await message.answer("🔍 Musiqa aniqlanmoqda...")
    file_id = message.voice.file_id if message.voice else message.audio.file_id
    file = await bot.get_file(file_id)
    file_path = f"downloads/{file_id}.ogg"

    os.makedirs("downloads", exist_ok=True)
    await bot.download_file(file.file_path, file_path)

    result = await identify_music(file_path)

    if result:
        query = result.replace("🎵 Qo'shiq nomi: ", "").replace("👤 Ijrochi: ", "").replace("\n", " ")
        await msg.edit_text(f"{result}\n\n📥 **Audio yuklanmoqda...**")
        audio_path = await download_audio(query)
        if audio_path and os.path.exists(audio_path):
            await message.answer_audio(audio=FSInputFile(audio_path), caption=f"✅ {query}")
            os.remove(audio_path)
        else:
            await message.answer("⚠️ Audio yuklab bo'lmadi.")
    else:
        await message.answer("😔 Musiqa topilmadi.")

    if os.path.exists(file_path): os.remove(file_path)
    await msg.delete()


@router.message(
    F.text.regexp(r'https?://(?:www\.)?(facebook\.com|fb\.watch|youtube\.com|youtu\.be|tiktok\.com|instagram\.com)/.+'))
async def handle_video(message: Message, bot: Bot):
    url = message.text
    msg = await message.answer("⏳ Video tahlil qilinmoqda...")

    video_path = await download_video(url)

    if video_path == "large":
        await message.answer("📁 Video juda katta (50MB+).")
    elif video_path and os.path.exists(video_path):
        try:
            await msg.edit_text("🚀 Video yuborilmoqda...")
            await message.answer_video(video=FSInputFile(video_path), caption="✅ Yuklab olindi")
            os.remove(video_path)
        except Exception as e:
            await message.answer(f"❌ Xato: {str(e)}")
    else:
        await message.answer("❌ Yuklab bo'lmadi.")
    await msg.delete()