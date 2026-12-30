import asyncio
import logging
import os
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from telegram import Update, InputMediaPhoto
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
MAX_BYTES = 49 * 1024 * 1024
ALLOWED_HOSTS = {"tiktok.com", "www.tiktok.com", "m.tiktok.com", "vm.tiktok.com", "vt.tiktok.com"}

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
log = logging.getLogger("shadow-downloader")


def valid_tiktok_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        return parsed.scheme in {"http", "https"} and any(
            host == domain or host.endswith("." + domain) for domain in ALLOWED_HOSTS
        )
    except Exception:
        return False


def locate_download(folder: str, prefix: str) -> Path:
    matches = sorted(Path(folder).glob(prefix + ".*"))
    matches = [p for p in matches if p.is_file() and not p.name.endswith(".part")]
    if not matches:
        raise RuntimeError("Downloaded file could not be located.")
    return matches[0]


def download_video(url: str, folder: str) -> tuple[str, dict]:
    output = str(Path(folder) / "video.%(ext)s")
    options = {
        "outtmpl": output,
        "format": "bestvideo*+bestaudio/best",
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 3,
        "max_filesize": MAX_BYTES,
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        try:
            filename = Path(ydl.prepare_filename(info))
            if not filename.exists() and filename.with_suffix(".mp4").exists():
                filename = filename.with_suffix(".mp4")
            if not filename.exists():
                filename = locate_download(folder, "video")
        except Exception:
            filename = locate_download(folder, "video")
    if filename.stat().st_size > MAX_BYTES:
        raise ValueError("ဗီဒီယိုဖိုင် 49 MB ကျော်နေပါတယ်။")
    return str(filename), info


def download_mp3(url: str, folder: str) -> str:
    output = str(Path(folder) / "audio.%(ext)s")
    options = {
        "outtmpl": output,
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 3,
        "max_filesize": MAX_BYTES,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.extract_info(url, download=True)
    path = Path(folder) / "audio.mp3"
    if not path.exists():
        path = locate_download(folder, "audio")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("MP3 ဖိုင် 49 MB ကျော်နေပါတယ်။")
    return str(path)


def extract_photo_urls(info: dict) -> list[str]:
    """Use only actual image URLs exposed by the extractor; never treat thumbnails as photo slides."""
    urls = []
    raw_images = info.get("images")
    if isinstance(raw_images, list):
        for item in raw_images:
            if isinstance(item, str):
                urls.append(item)
            elif isinstance(item, dict):
                candidate = item.get("url") or item.get("src")
                if candidate:
                    urls.append(candidate)
    entries = info.get("entries")
    if isinstance(entries, list):
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            candidate = entry.get("url")
            if candidate and str(candidate).startswith(("http://", "https://")):
                # Accept only entries explicitly identified as image/photo.
                if entry.get("ext") in {"jpg", "jpeg", "png", "webp"} or entry.get("media_type") == "photo":
                    urls.append(candidate)
    return list(dict.fromkeys(urls))


def download_photos(urls: list[str], folder: str) -> list[str]:
    saved = []
    for i, url in enumerate(urls, 1):
        suffix = ".jpg"
        lower = url.lower().split("?")[0]
        for ext in (".jpeg", ".png", ".webp"):
            if lower.endswith(ext):
                suffix = ext
                break
        target = Path(folder) / f"photo_{i:03d}{suffix}"
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=30) as response, open(target, "wb") as out:
            out.write(response.read())
        if target.stat().st_size <= MAX_BYTES:
            saved.append(str(target))
    return saved


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "မင်္ဂလာပါ။ SHADOW TikTok Downloader Bot ပါ။\n\n"
        "TikTok video link ပို့ပါ။ Bot က ရနိုင်သမျှ အမြင့်ဆုံး source quality နဲ့ Video၊ "
        "အသံသီးသန့် MP3 ကို ပို့ပေးပါမယ်။ Extractor က photo slides တွေကို ထုတ်ပေးနိုင်တဲ့ post ဖြစ်ရင် ပုံတွေလည်း ပို့ပေးပါမယ်။"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "အသုံးပြုပုံ:\n1. TikTok မှ Share > Copy Link ကိုရွေးပါ။\n2. Link ကို ဒီ Bot ဆီပို့ပါ။\n\n"
        "Video အတွက် ရနိုင်သမျှ အမြင့်ဆုံး source quality ကို ရွေးပါတယ်။ MP3 ကို သီးသန့်လည်း ပို့ပါတယ်။\n"
        "Photo post များကို yt-dlp က image slide URL များ ထုတ်ပေးနိုင်မှ ပို့နိုင်ပါတယ်။\n"
        "မူရင်း source က watermark-free ဖိုင်မပေးပါက Bot က watermark ဖယ်ရှားမပေးပါ။"
    )


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    url = (message.text or "").strip()
    if not valid_tiktok_url(url):
        await message.reply_text("မှန်ကန်တဲ့ TikTok URL ကို ပို့ပေးပါ။")
        return

    status = await message.reply_text("⏳ HD Video နဲ့ MP3 ကို ရယူနေပါတယ်...")
    await context.bot.send_chat_action(message.chat_id, ChatAction.UPLOAD_VIDEO)
    try:
        with tempfile.TemporaryDirectory(prefix="shadow_") as folder:
            video_path, info = await asyncio.to_thread(download_video, url, folder)
            title = (info.get("title") or "").strip()
            caption = "✅ Video Download ပြီးပါပြီ\nရရှိနိုင်သမျှ အမြင့်ဆုံး source quality"
            if title:
                caption += "\n" + title[:500]
            with open(video_path, "rb") as video:
                await message.reply_video(
                    video=video, caption=caption, supports_streaming=True,
                    read_timeout=180, write_timeout=180, connect_timeout=30,
                )

            await status.edit_text("🎵 MP3 အသံဖိုင်ကို ပြင်ဆင်နေပါတယ်...")
            try:
                mp3_path = await asyncio.to_thread(download_mp3, url, folder)
                with open(mp3_path, "rb") as audio:
                    await message.reply_audio(
                        audio=audio, title=(title[:200] or "TikTok Audio"),
                        filename="shadow_audio.mp3",
                        read_timeout=180, write_timeout=180, connect_timeout=30,
                    )
            except Exception as audio_exc:
                log.exception("MP3 extraction failed")
                await message.reply_text(f"⚠️ Video ရပါပြီ၊ MP3 သီးသန့် မရနိုင်ပါ: {str(audio_exc)[:250]}")

            photo_urls = extract_photo_urls(info)
            if photo_urls:
                await status.edit_text("🖼️ Photo များကို ရယူနေပါတယ်...")
                try:
                    photo_paths = await asyncio.to_thread(download_photos, photo_urls, folder)
                    for start_idx in range(0, len(photo_paths), 10):
                        batch = photo_paths[start_idx:start_idx + 10]
                        media = []
                        handles = []
                        try:
                            for path in batch:
                                handle = open(path, "rb")
                                handles.append(handle)
                                media.append(InputMediaPhoto(media=handle))
                            await message.reply_media_group(media=media)
                        finally:
                            for handle in handles:
                                handle.close()
                except Exception:
                    log.exception("Photo download failed")
                    await message.reply_text("⚠️ ဒီ Photo Post ရဲ့ ပုံတွေကို ရယူလို့မရပါ။")
            else:
                await message.reply_text(
                    "ℹ️ ဒီ Link မှာ yt-dlp က သီးခြား Photo slide URL များ မပေးထားပါ။ "
                    "ဒါကြောင့် Photo များကို မရယူနိုင်ခဲ့ပါ။"
                )
        await status.delete()
    except Exception as exc:
        log.exception("Download failed")
        error = str(exc)[:450]
        await status.edit_text(
            "❌ ဒီ TikTok ကို ရယူလို့မရပါ။ Link သက်တမ်းကုန်ခြင်း၊ TikTok က ကန့်သတ်ထားခြင်း "
            "သို့မဟုတ် ဖိုင်ကြီးလွန်းခြင်း ဖြစ်နိုင်ပါတယ်။\n\nအသေးစိတ်: " + error
        )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing. .env ဖိုင်ထဲ BOT_TOKEN ထည့်ပါ။")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    log.info("SHADOW Downloader Bot is starting...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
