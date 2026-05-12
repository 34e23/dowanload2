import os
import uuid
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile
import yt_dlp

TOKEN = "8607796997:AAG-E9ddCAzFl0ih-DeYXxunhCqPRdmaRyI"

bot = Bot(token=TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("نورت شركة ياقوت يا صديقي ❤️\nاديني اللينك")


def download_video(url: str, filename: str, progress_data: dict):
    def progress_hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)

            if total:
                percent = int(downloaded * 100 / total)
                progress_data["percent"] = percent

        elif d["status"] == "finished":
            progress_data["percent"] = 100

    options = {
        "outtmpl": filename,
        "format": "mp4/best",
        "quiet": True,
        "noplaylist": True,
        "progress_hooks": [progress_hook],
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])


async def progress_message(message: types.Message, progress_data: dict):
    sent = await message.answer("ثواني يا صديقي ⏳")

    last_percent = -1
    emojis = ["⏳", "🔽", "📥", "⚡", "🚀"]

    while progress_data["percent"] < 100:
        percent = progress_data["percent"]

        if percent != last_percent:
            emoji = emojis[(percent // 10) % len(emojis)]

            try:
                await sent.edit_text(f"{emoji} جاري التنزيل...\nوصلنا لـ {percent}%")
            except:
                pass

            last_percent = percent

        await asyncio.sleep(1)

    try:
        await sent.edit_text("✅ التحميل خلص، جاري إرسال الفيديو...")
    except:
        pass


@dp.message()
async def handle_message(message: types.Message):
    url = message.text.strip()

    if not url.startswith("http"):
        await message.answer("ابعت لينك صحيح يا صديقي ❤️")
        return

    filename = f"{uuid.uuid4()}.mp4"
    progress_data = {"percent": 0}

    progress_task = asyncio.create_task(progress_message(message, progress_data))

    try:
        await asyncio.to_thread(download_video, url, filename, progress_data)

        await progress_task

        video = FSInputFile(filename)
        await message.answer_video(
            video,
            caption="شرفت شركة ياقوت يا صديقي ❤️"
        )

    except Exception as e:
        progress_task.cancel()
        await message.answer("حصل خطأ أثناء التحميل يا صديقي. جرب لينك تاني.")

    finally:
        if os.path.exists(filename):
            os.remove(filename)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())