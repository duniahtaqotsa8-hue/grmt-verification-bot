import telebot
from telebot import types

# --- CONFIGURATION ---
API_TOKEN = '8603403249:AAERpVjpyZNxLeWi3NJnQ7StcfLfZGoaIMA'  # BotFather se mila hua token yahan dalein
ADMIN_ID = 6799820379  # Aapki Admin ID
CHANNEL_USERNAME = '@grmtleaks'  # Apne channel ka username (@ ke sath)
# ---------------------

bot = telebot.TeleBot(API_TOKEN)

user_states = {}
current_file = {"file_id": None, "file_type": None, "file_name": None}

def check_user_joined(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except Exception:
        return False

@bot.message_handler(commands=['start'])
def welcome(message):
    user_id = message.from_user.id
    
    if user_id == ADMIN_ID:
        bot.send_message(
            user_id, 
            "📋 *Welcome to the Admin Panel*\n\nPlease send or forward the file (Document, Video, or Photo) that you want to set for users.",
            parse_mode="Markdown"
        )
        user_states[user_id] = "waiting_for_file"
        return

    if check_user_joined(user_id):
        send_configured_file(user_id)
    else:
        send_join_request(user_id)

def send_join_request(user_id):
    markup = types.InlineKeyboardMarkup()
    btn_join = types.InlineKeyboardButton("📢 Join Official Channel", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")
    btn_verify = types.InlineKeyboardButton("✅ Verify & Get File", callback_data="verify_join")
    markup.add(btn_join)
    markup.add(btn_verify)
    
    bot.send_message(
        user_id,
        "👋 *Welcome!*\n\nTo access the requested file, you must first join our official channel.\n\nPlease click the button below to join, then click 'Verify'.",
        reply_markup=markup,
        parse_mode="Markdown"
    )

def send_configured_file(user_id):
    if not current_file["file_id"]:
        bot.send_message(user_id, "⚠️ *Error*: No file has been configured by the admin yet.")
        return
        
    bot.send_message(user_id, "✅ *Verification Successful!*\n\nYour requested file is attached below:")
    
    if current_file["file_type"] == "document":
        bot.send_document(user_id, current_file["file_id"])
    elif current_file["file_type"] == "video":
        bot.send_video(user_id, current_file["file_id"])
    elif current_file["file_type"] == "photo":
        bot.send_photo(user_id, current_file["file_id"])

@bot.callback_query_handler(func=lambda call: call.data == "verify_join")
def handle_verification(call):
    user_id = call.from_user.id
    bot.answer_callback_query(call.id, text="Verifying your join status... Please wait.", show_alert=False)
    
    if check_user_joined(user_id):
        bot.delete_message(call.message.chat.id, call.message.message_id)
        send_configured_file(user_id)
    else:
        bot.answer_callback_query(call.id, text="❌ Access Denied! You have not joined the channel yet.", show_alert=True)

@bot.message_handler(content_types=['document', 'video', 'photo'])
def handle_admin_file(message):
    user_id = message.from_user.id
    
    if user_id == ADMIN_ID and user_states.get(user_id) == "waiting_for_file":
        if message.document:
            current_file["file_id"] = message.document.file_id
            current_file["file_type"] = "document"
            current_file["file_name"] = message.document.file_name
        elif message.video:
            current_file["file_id"] = message.video.file_id
            current_file["file_type"] = "video"
            current_file["file_name"] = "Video File"
        elif message.photo:
            current_file["file_id"] = message.photo[-1].file_id
            current_file["file_type"] = "photo"
            current_file["file_name"] = "Photo File"
            
        user_states[user_id] = None
        bot.send_message(user_id, f"✅ *Success!*\n\nCurrent file updated to: *{current_file['file_name']}*\n\nNormal users will now get this file after verification.", parse_mode="Markdown")

bot.infinity_polling()

