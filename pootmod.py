import telebot
from telebot import types
import os

# ضع التوكن الخاص بك هنا
API_TOKEN = 'YOUR_BOT_TOKEN_HERE'
bot = telebot.TeleBot(API_TOKEN)

# التأكد من وجود مجلد لحفظ الملفات
if not os.path.exists('uploads'):
    os.makedirs('uploads')

# دالة لإنشاء الأزرار الرئيسية
def main_menu():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton('🚀 رفع ملف جديد')
    btn2 = types.KeyboardButton('ℹ️ تعليمات')
    btn3 = types.KeyboardButton('📊 الإحصائيات')
    markup.add(btn1, btn2, btn3)
    return markup

# التعامل مع أمر /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "أهلاً بك في بوت رفع الملفات! اختر من القائمة أدناه:", reply_markup=main_menu())

# التعامل مع النصوص (الأزرار)
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    if message.text == '🚀 رفع ملف جديد':
        bot.send_message(message.chat.id, "من فضلك أرسل الملف الآن (مستند، صورة، أو فيديو).")
    elif message.text == 'ℹ️ تعليمات':
        bot.send_message(message.chat.id, "هذا البوت يساعدك على رفع ملفاتك إلى الاستضافة بسرعة.")
    elif message.text == '📊 الإحصائيات':
        bot.send_message(message.chat.id, "سيتم عرض حجم الملفات المرفوعة قريباً.")

# التعامل مع استقبال الملفات (Documents)
@bot.message_handler(content_types=['document', 'photo', 'video'])
def handle_docs_photo_videos(message):
    try:
        # تحديد نوع الملف والحصول على معرفه
        if message.content_type == 'document':
            file_info = bot.get_file(message.document.file_id)
            file_name = message.document.file_name
        elif message.content_type == 'video':
            file_info = bot.get_file(message.video.file_id)
            file_name = f"video_{message.video.file_id[:5]}.mp4"
        else: # للصور
            file_info = bot.get_file(message.photo[-1].file_id)
            file_name = f"photo_{message.photo[-1].file_id[:5]}.jpg"

        # تحميل الملف من سيرفر تليجرام وحفظه في الاستضافة
        downloaded_file = bot.download_file(file_info.file_path)
        save_path = f'uploads/{file_name}'
        
        with open(save_path, 'wb') as new_file:
            new_file.write(downloaded_file)

        # أزرار شفافة (Inline Buttons) تظهر بعد الرفع
        inline_markup = types.InlineKeyboardMarkup()
        btn_link = types.InlineKeyboardButton("🔗 رابط الملف", url=f"https://your-domain.com/{save_path}")
        btn_del = types.InlineKeyboardButton("❌ حذف", callback_data="delete_file")
        inline_markup.add(btn_link, btn_del)

        bot.reply_to(message, f"✅ تم رفع الملف بنجاح باسم: {file_name}", reply_markup=inline_markup)
        
    except Exception as e:
        bot.reply_to(message, f"❌ حدث خطأ أثناء الرفع: {e}")

bot.infinity_polling()
