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

# Hàm thêm tiền tố và rút gọn liên kết
def add_prefix_and_shorten(text):
    # Tìm tất cả các URL trong văn bản
    urls = re.findall(r'https?://[^\s]+', text)
    
    # Kiểm tra xem tất cả các liên kết có phải là của Shopee hoặc Lazada không
    for url in urls:
        if 'shopee.vn' not in url and 'lazada.vn' not in url:
            return text  # Nếu có bất kỳ link nào không phải Shopee hoặc Lazada, bỏ qua và trả lại văn bản gốc
    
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
                text = text.replace(url, shortened_url)
    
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
        return response.json()['data']['tiny_url']
    else:
        print("Error shortening URL:", response.json())
        return None

# Xử lý tin nhắn
@client.on(events.NewMessage)
async def handler(event):
    input_text = event.message.message
    modified_text = add_prefix_and_shorten(input_text)
    await event.reply(modified_text)

client.run_until_disconnected()
