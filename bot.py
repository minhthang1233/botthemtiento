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

# Hàm kiểm tra liên kết có phải của Shopee hoặc Lazada không
def is_shopee_or_lazada(url):
    return 'shopee.vn' in url or 'lazada.vn' in url

# Hàm thêm tiền tố và rút gọn liên kết
def add_prefix_and_shorten(text):
    # Lấy tất cả các URL trong tin nhắn
    urls = re.findall(r'https?://[^\s]+', text)
    
    # Kiểm tra xem tất cả các link có phải là Shopee hoặc Lazada không
    for url in urls:
        if not is_shopee_or_lazada(url):
            # Nếu phát hiện có link không phải Shopee hoặc Lazada, bỏ qua tin nhắn
            return text
    
    # Nếu tất cả liên kết đều hợp lệ (Shopee hoặc Lazada), thêm tiền tố và rút gọn liên kết
    for url in urls:
        # Thêm tiền tố cho liên kết Shopee
        if 'shopee.vn' in url:
            text = text.replace(url, f'https://shope.ee/an_redir?origin_link={url}&affiliate_id=17305270177&sub_id=0')
        
        # Thêm tiền tố cho liên kết Lazada
        elif 'lazada.vn' in url:
            text = text.replace(url, f'https://c.lazada.vn/t/c.Ywv1?url={url}&sub_aff_id=246331340')
        
        # Rút gọn liên kết với TinyURL
        if is_shopee_or_lazada(url):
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
    # Nếu có sự thay đổi, trả lời với nội dung đã được sửa, nếu không trả lại tin nhắn ban đầu
    if modified_text != input_text:
        await event.reply(modified_text)

client.run_until_disconnected()
