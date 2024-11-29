import os
import re
import requests
from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaWebPage

# Sử dụng các biến môi trường trên Heroku cho API_ID, API_HASH, BOT_TOKEN
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
TINYURL_API_KEY = os.getenv("TINYURL_API_KEY")

# Khởi tạo bot
client = TelegramClient('bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# Hàm thêm tiền tố và rút gọn liên kết
def add_prefix_and_shorten(text):
    try:
        # Thêm tiền tố cho liên kết Shopee
        text = re.sub(
            r'https?://(s\.shopee\.vn|shope\.ee)/[^\s]+',
            lambda match: f'https://shope.ee/an_redir?origin_link={match.group(0)}&affiliate_id=17305270177&sub_id=0',
            text,
        )

        # Thêm tiền tố cho liên kết Lazada
        text = re.sub(
            r'https?://(s\.lazada\.vn|lazada\.vn)/[^\s]+',
            lambda match: f'https://c.lazada.vn/t/c.Ywv1?url={match.group(0)}&sub_aff_id=246331340',
            text,
        )

        # Rút gọn các liên kết Shopee và Lazada
        urls = re.findall(r'https?://[^\s]+', text)
        for url in urls:
            if "shopee.vn" in url or "lazada.vn" in url:
                shortened_url = shorten_url(url)
                if shortened_url:
                    text = text.replace(url, shortened_url)

        return text
    except Exception as e:
        print(f"Error in add_prefix_and_shorten: {e}")
        return text

# Hàm rút gọn URL
def shorten_url(url):
    try:
        headers = {
            'Authorization': f'Bearer {TINYURL_API_KEY}',
            'Content-Type': 'application/json',
        }
        data = {"url": url}
        response = requests.post("https://api.tinyurl.com/create", json=data, headers=headers)
        if response.status_code == 200:
            shortened_url = response.json().get('data', {}).get('tiny_url', None)
            return shortened_url
        else:
            print(f"Error shortening URL: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error in shorten_url: {e}")
    return None

# Xử lý tin nhắn
@client.on(events.NewMessage)
async def handler(event):
    try:
        input_text = event.message.message or ""
        print(f"Received message: {input_text}")  # Log tin nhắn

        # Kiểm tra nếu tin nhắn có chứa liên kết
        if re.search(r'https?://[^\s]+', input_text):
            modified_text = add_prefix_and_shorten(input_text)

            # Xử lý tin nhắn có media
            if event.message.media:
                await client.send_file(
                    event.chat_id,
                    file=event.message.media,
                    caption=modified_text,
                )
            else:
                await event.reply(modified_text)

            # Xóa tin nhắn gốc sau khi xử lý
            await event.message.delete()

        # Xử lý tin nhắn chỉ có media (không có liên kết)
        elif event.message.media:
            await client.send_file(
                event.chat_id,
                file=event.message.media,
                caption=event.message.message or "",
            )
            await event.message.delete()
    except Exception as e:
        print(f"Error in handler: {e}")

# Chạy bot
client.run_until_disconnected()
