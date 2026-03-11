import threading
from flask import Flask, render_template_string, request
from pyrogram import Client, filters
from pymongo import MongoClient

# --- CONFIGURATION ---
# Yahan apna MongoDB URL dalein (Database ke bina code nahi chalega)
MONGO_URL = "YOUR_MONGODB_ATLAS_URL" 
db_client = MongoClient(MONGO_URL)
db = db_client['multi_bot_db']

app = Flask(__name__)

# --- BOT LOGIC ---
def start_bot_instance(token, aid, ahash):
    try:
        app_bot = Client(f"session_{token[:8]}", api_id=aid, api_hash=ahash, bot_token=token)
        
        @app_bot.on_message(filters.command("start"))
        async def start(c, m):
            await m.reply_text("✅ Bot Connected!\nUse /presets to see editing materials.")

        @app_bot.on_message(filters.command("presets"))
        async def presets(c, m):
            items = db.materials.find()
            text = "📂 **Editing Materials:**\n\n"
            for i in items:
                text += f"✨ {i['name']}\n🔗 Link: {i['link']}\n\n"
            await m.reply_text(text if "✨" in text else "No materials found.")

        app_bot.run()
    except Exception as e:
        print(f"Error: {e}")

# --- ADMIN PANEL UI ---
HTML_UI = '''
<!DOCTYPE html>
<html>
<head>
    <title>Multi-Bot Admin</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: sans-serif; background: #111; color: white; padding: 20px; }
        .card { background: #222; padding: 15px; border-radius: 10px; margin-bottom: 20px; border: 1px solid #444; }
        input { width: 90%; padding: 10px; margin: 10px 0; border-radius: 5px; border: none; }
        button { width: 100%; padding: 10px; background: #0088cc; color: white; border: none; border-radius: 5px; cursor: pointer; }
    </style>
</head>
<body>
    <div class="card">
        <h2>🚀 Add New Bot</h2>
        <form action="/add_bot" method="post">
            <input type="text" name="token" placeholder="Bot Token" required>
            <input type="text" name="aid" placeholder="API ID" required>
            <input type="text" name="ahash" placeholder="API Hash" required>
            <button type="submit">Start Bot</button>
        </form>
    </div>
    <div class="card">
        <h2>📤 Upload Material</h2>
        <form action="/upload" method="post">
            <input type="text" name="name" placeholder="Material Name" required>
            <input type="text" name="link" placeholder="Download Link" required>
            <button type="submit" style="background: #28a745;">Publish to All Bots</button>
        </form>
    </div>
</body>
</html>
'''

@app.route('/')
def home(): return render_template_string(HTML_UI)

@app.route('/add_bot', methods=['POST'])
def add_bot():
    t, ai, ah = request.form.get('token'), request.form.get('aid'), request.form.get('ahash')
    threading.Thread(target=start_bot_instance, args=(t, int(ai), ah)).start()
    return "Bot Started! <a href='/'>Go Back</a>"

@app.route('/upload', methods=['POST'])
def upload():
    db.materials.insert_one({"name": request.form.get('name'), "link": request.form.get('link')})
    return "Uploaded! <a href='/'>Go Back</a>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
