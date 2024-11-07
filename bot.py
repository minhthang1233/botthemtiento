import os
import re
import requests
from telethon import TelegramClient, events

# Sử dụng các biến môi trường trên Heroku cho API_ID, API_HASH, BOT_TOKEN
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
TINYURL_API_KEY = os.getenv("TINYURL_API_KEY")

# Khởi tạo bot
client = TelegramClient('bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# Hàm kiểm tra và thêm tiền tố + rút gọn liên kết
def add_prefix_and_shorten(text):
    # Tìm tất cả các liên kết trong tin nhắn
    urls = re.findall(r'https?://[^\s]+', text)

    # Kiểm tra nếu tất cả các liên kết đều là của Shopee hoặc Lazada
    if all('shopee.vn' in url or 'lazada.vn' in url for url in urls):
        # Thêm tiền tố cho liên kết Shopee
        text = re.sub(r'https://(s\.shopee\.vn|shope\.ee)/[^\s]+', 
                      lambda match: f'https://shope.ee/an_redir?origin_link={match.group(0)}&affiliate_id=17305270177&sub_id=0', 
                      text)
        
        # Thêm tiền tố cho liên kết Lazada
        text = re.sub(r'https://(s\.lazada\.vn|lazada\.vn)/[^\s]+', 
                      lambda match: f'https://c.lazada.vn/t/c.Ywv1?url={match.group(0)}&sub_aff_id=246331340', 
                      text)
        
        # Rút gọn chỉ các liên kết Shopee và Lazada
        for url in urls:
            if 'shopee.vn' in url or 'lazada.vn' in url:
                shortened_url = shorten_url(url)
                if shortened_url:
                    text = text.replace(url, shortened_url)  # Thay thế liên kết gốc bằng liên kết rút gọn

    # Nếu có liên kết khác ngoài Shopee hoặc Lazada, bỏ qua và không sửa đổi tin nhắn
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
    input_text = event.message.message
    modified_text = add_prefix_and_shorten(input_text)
    
    # Nếu không có liên kết Shopee hoặc Lazada, bỏ qua tin nhắn
    if modified_text == input_text:
        return  # Bỏ qua tin nhắn nếu không có link hợp lệ
    
    await event.reply(modified_text)

client.run_until_disconnected()
