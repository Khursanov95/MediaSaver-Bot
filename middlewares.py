from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message
from core import get_required_channel
from config import ADMIN_ID


class CheckSubMiddleware(BaseMiddleware):
    async def __call__(
            self,
            handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
            event: Message,
            data: Dict[str, Any]
    ) -> Any:
        channel = get_required_channel()

        # Agar kanal belgilanmagan bo'lsa yoki foydalanuvchi admin bo'lsa - o'tkazib yuboramiz
        if not channel or event.from_user.id == ADMIN_ID:
            return await handler(event, data)

        try:
            member = await event.bot.get_chat_member(chat_id=channel, user_id=event.from_user.id)
            if member.status in ["member", "administrator", "creator"]:
                return await handler(event, data)
        except Exception:
            # Agar bot kanal admini bo'lmasa yoki kanal topilmasa
            pass

        await event.answer(
            f"⚠️ Botdan foydalanish uchun kanalimizga a'zo bo'ling:\n{channel}\n\n"
            "A'zo bo'lgach, qayta urinib ko'ring."
        )
        return