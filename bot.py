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

# ID người dùng cần xóa tin nhắn (ví dụ: q682783)
DISALLOWED_USER_ID = 682783  # Thay ID của người dùng bạn muốn xóa tin nhắn

# Hàm thêm tiền tố và rút gọn liên kết
def add_prefix_and_shorten(text):
    # Thêm tiền tố cho liên kết Shopee
    text = re.sub(r'https://(s\.shopee\.vn|shope\.ee)/[^\s]+', 
                  lambda match: f'https://shope.ee/an_redir?origin_link={match.group(0)}&affiliate_id=17305270177&sub_id=0', 
                  text)
    
    # Thêm tiền tố cho liên kết Lazada
    text = re.sub(r'https://(s\.lazada\.vn|lazada\.vn)/[^\s]+', 
                  lambda match: f'https://c.lazada.vn/t/c.Ywv1?url={match.group(0)}&sub_aff_id=246331340', 
                  text)
    
    # Rút gọn chỉ các liên kết Shopee và Lazada
    urls = re.findall(r'https?://[^\s]+', text)
    for url in urls:
        # Kiểm tra nếu URL là của Shopee hoặc Lazada
        if 'shopee.vn' in url or 'lazada.vn' in url:
            shortened_url = shorten_url(url)
            if shortened_url:
                text = text.replace(url, shortened_url)  # Thay thế liên kết gốc bằng liên kết rút gọn
    
    return text

def shorten_url(url):
    headers = {
        'Authorization': f'Bearer {TINYURL_API_KEY}',
        'Content-Type': 'application/json'
    }
    data = {
        "url": url
    }
    response = requests.post("https://api.tinyurl.com/create", json=data, headers=headers)
    if response.status_code == 200:
        shortened_url = response.json().get('data', {}).get('tiny_url', None)
        if shortened_url:
            return shortened_url
        else:
            print("Error: Không nhận được link rút gọn từ TinyURL.")
    else:
        print(f"Error shortening URL: {response.status_code} - {response.text}")
    return None

# Xử lý tin nhắn
@client.on(events.NewMessage)
async def handler(event):
    try:
        input_text = event.message.message
        user_id = event.message.sender_id  # Lấy ID người gửi tin nhắn
        
        # Kiểm tra nếu tin nhắn đến từ người dùng không mong muốn
        if user_id == DISALLOWED_USER_ID:
            # Xóa tin nhắn đến từ người dùng này
            await event.message.delete()
            print(f"Đã xóa tin nhắn từ người dùng ID: {user_id}")
            return  # Dừng xử lý thêm cho tin nhắn này

        # Kiểm tra nếu tin nhắn có chứa liên kết
        if re.search(r'https?://[^\s]+', input_text):
            modified_text = add_prefix_and_shorten(input_text)
            
            # Kiểm tra nếu tin nhắn có media (hình ảnh, video, tài liệu, v.v.)
            if event.message.media:
                # Kiểm tra loại media trước khi gửi
                if isinstance(event.message.media, MessageMediaWebPage):
                    print("MessageMediaWebPage không thể gửi dưới dạng file.")
                    await event.reply(modified_text)  # Gửi lại dưới dạng văn bản
                else:
                    # Gửi tin nhắn mới với media và liên kết đã chỉnh sửa
                    await client.send_file(
                        event.chat_id,
                        file=event.message.media,
                        caption=modified_text  # Đính kèm chú thích với liên kết đã sửa
                    )
            else:
                # Gửi tin nhắn văn bản nếu không có media
                await event.reply(modified_text)
            
            # Xóa tin nhắn gốc sau khi xử lý
            await event.message.delete()
    except Exception as e:
        print(f"Error processing message: {e}")

# Chạy bot
client.run_until_disconnected()
