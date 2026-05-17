import os
import asyncio
from pyrogram import Client, filters
from aiohttp import web

# --- CONFIGURATION (আপনার আসল টোকেন ও আইডি এখানে বসানো হলো) ---
API_ID = 37205888
API_HASH = "79b7a209ebe851490a800d0b2451a859"
BOT_TOKEN = "8638627428:AAFYSelNTv7Tb3Tdnz4u_XYnqVa2Jvovr2E"

PORT = int(os.environ.get("PORT", 8080))

# Replit এর লাইভ ডোমেইন অটো ডিটেক্ট করার জন্য
SERVER_URL = f"https://{os.environ.get('REPL_SLUG')}.{os.environ.get('REPL_OWNER')}.repl.co"
if os.environ.get('REPL_PUBLIC_DOMAIN'):
    SERVER_URL = f"https://{os.environ.get('REPL_PUBLIC_DOMAIN')}"

bot = Client("XWorldStream", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
routes = web.RouteTableDef()

@bot.on_message(filters.command("start"))
async def start(c, m):
    print("Start received")
    await m.reply_text("**বোট এক্টিভ আছে শান্ত ভাই!**\n\nযেকোনো .mp4 ভিডিও আমার কাছে ফরোয়ার্ড বা আপলোড করুন।")

@bot.on_message(filters.video | filters.document)
async def handle_file(c, m):
    print("Video received")
    media = m.video or m.document
    
    # ফাইল mp4 না হলে অ্যালার্ট দেবে
    if media.file_name and not media.file_name.endswith('.mp4'):
        await m.reply_text("❌ শান্ত ভাই, শুধু .mp4 ভিডিও পাঠান!")
        return
        
    msg = await m.reply_text("⏳ লিঙ্ক তৈরি হচ্ছে শান্ত ভাই...")
    
    # ডিরেক্ট স্ট্রিমিং লিঙ্ক ফরম্যাট
    file_name = media.file_name or "video.mp4"
    stream_link = f"{SERVER_URL}/video/{m.chat.id}_{m.id}/{file_name}"
    
    await msg.edit_text(f"**🎉 আপনার ডিরেক্ট লিঙ্ক রেডি:**\n\n`{stream_link}`")

@routes.get("/video/{file_info}/{file_name}")
async def stream_handler(request):
    file_info = request.match_info["file_info"]
    try:
        chat_id, msg_id = map(int, file_info.split("_"))
        message = await bot.get_messages(chat_id, msg_id)
        media = message.video or message.document
        
        res = web.StreamResponse(status=200, reason="OK", headers={
            "Content-Type": "video/mp4",
            "Content-Disposition": f"inline; filename=\"{media.file_name or 'video.mp4'}\"",
            "Accept-Ranges": "bytes"
        })
        await res.prepare(request)
        async for chunk in bot.stream_media(media):
            await res.write(chunk)
        return res
    except Exception as e:
        print(f"Error: {e}")
        return web.Response(text=str(e), status=500)

async def main():
    await bot.start()
    app = web.Application()
    app.add_routes(routes)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", PORT).start()
    print(f"Server is live on {SERVER_URL}")
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
