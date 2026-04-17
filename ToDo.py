from balethon import Client
from asyncio import sleep, create_task
import json
import os

# ============================================
# راه‌اندازی ربات
# ============================================
BOT_TOKEN = "620908832:ymz2iJ7iBhcF7uXvS1MP6FpDa_-RMjZz-3Y"
bot = Client(BOT_TOKEN)

# ============================================
# ذخیره‌سازی داده‌ها
# ============================================
DATA_FILE = "user_data.json"

def load_data():
    """بارگذاری داده‌ها از فایل"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"user_states": {}, "tasks": {}}

def save_data(data):
    """ذخیره داده‌ها در فایل"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# بارگذاری اولیه
data = load_data()
user_states = data["user_states"]
tasks = data["tasks"]  # {user_id: {task_id: {"name": ..., "time": ..., "remaining": ...}}}

# ============================================
# مدیریت تسک‌های زمان‌بندی شده
# ============================================
async def set_timeout(user_id, task_id, name, time_minutes, message):
    """اجرای تسک بعد از زمان مشخص"""
    try:
        remaining = time_minutes * 60
        while remaining > 0:
            await sleep(min(remaining, 60))  # هر دقیقه چک کن
            remaining -= 60
            
            # اگر تسک کنسل شده، خارج شو
            if task_id not in tasks.get(str(user_id), {}):
                return
        
        # ارسال یادآوری
        await message.reply(
            f"⏰ **یادآوری!**\n\n"
            f"📝 فعالیت: {name}\n"
            f"⏱️ زمان تعیین شده: {time_minutes} دقیقه\n\n"
            f"این تسک انجام شد؟ برای حذف: /delete {task_id}"
        )
        
        # حذف خودکار بعد از اطلاع‌رسانی
        if str(user_id) in tasks and task_id in tasks[str(user_id)]:
            del tasks[str(user_id)][task_id]
            save_data(data)
            
    except Exception as e:
        print(f"Error in set_timeout: {e}")

# ============================================
# دستورات ربات
# ============================================
@bot.on_message()
async def answer_message(message):
    text = message.text.strip()
    user_id = message.author.id
    user_id_str = str(user_id)
    
    # اطمینان از وجود داده‌های کاربر
    if user_id_str not in user_states:
        user_states[user_id_str] = {"step": "idle"}
    if user_id_str not in tasks:
        tasks[user_id_str] = {}

    # ============================================
    # دستورات اصلی
    # ============================================
    
    # /start - شروع
    if text == "/start":
        await message.reply(
            "👋 **به ربات یادآوری خوش آمدید!**\n\n"
            "📌 **دستورات:**\n"
            "/new - ایجاد تسک جدید\n"
            "/list - لیست تسک‌های فعال\n"
            "/delete [id] - حذف تسک\n"
            "/cancel - لغو عملیات جاری\n"
            "/help - راهنما\n"
        )
    
    # /help - راهنما
    elif text == "/help":
        await message.reply(
            "📖 **راهنمای استفاده:**\n\n"
            "1️⃣ برای ایجاد تسک جدید: /new\n"
            "2️⃣ سپس نام فعالیت را وارد کنید\n"
            "3️⃣ زمان را به دقیقه وارد کنید\n"
            "4️⃣ در زمان مشخص شده یادآوری دریافت می‌کنید\n\n"
            "💡 نکته: می‌توانید چندین تسک همزمان داشته باشید"
        )
    
    # /cancel - لغو عملیات جاری
    elif text == "/cancel":
        if user_states[user_id_str]["step"] != "idle":
            user_states[user_id_str] = {"step": "idle"}
            save_data(data)
            await message.reply("❌ عملیات جاری لغو شد.")
        else:
            await message.reply("ℹ️ هیچ عملیاتی در حال انجام نیست.")
    
    # /list - لیست تسک‌ها
    elif text == "/list":
        if not tasks.get(user_id_str):
            await message.reply("📋 لیست تسک‌های شما خالی است.\nبرای ایجاد تسک جدید: /new")
        else:
            msg = "📋 **تسک‌های فعال شما:**\n\n"
            for task_id, task_data in tasks[user_id_str].items():
                msg += f"🆔 `{task_id}`\n"
                msg += f"   📝 {task_data['name']}\n"
                msg += f"   ⏱️ {task_data['time']} دقیقه\n\n"
            msg += "\n💡 برای حذف: /delete [id]"
            await message.reply(msg)
    
    # /delete - حذف تسک
    elif text.startswith("/delete"):
        parts = text.split()
        if len(parts) < 2:
            await message.reply("❌ لطفاً آیدی تسک را وارد کنید.\nمثال: /delete 1")
        else:
            task_id = parts[1]
            if user_id_str in tasks and task_id in tasks[user_id_str]:
                task_name = tasks[user_id_str][task_id]["name"]
                del tasks[user_id_str][task_id]
                save_data(data)
                await message.reply(f"✅ تسک «{task_name}» حذف شد.")
            else:
                await message.reply("❌ تسکی با این آیدی یافت نشد.")
    
    # ============================================
    # مکالمه چند مرحله‌ای
    # ============================================
    
    # شروع ایجاد تسک جدید
    elif text == "/new":
        user_states[user_id_str] = {"step": "waiting_name"}
        save_data(data)
        await message.reply("🆕 **تسک جدید**\n\n"
                           "لطفاً نام فعالیت را وارد کنید:")
    
    # دریافت نام تسک
    elif user_states[user_id_str]["step"] == "waiting_name":
        name = text.strip()
        if len(name) < 2:
            await message.reply("❌ نام باید حداقل ۲ کاراکتر باشد. دوباره تلاش کنید:")
            return
        if len(name) > 100:
            await message.reply("❌ نام نباید بیشتر از ۱۰۰ کاراکتر باشد. دوباره تلاش کنید:")
            return
            
        user_states[user_id_str] = {
            "step": "waiting_time",
            "data": {"name": name}
        }
        save_data(data)
        await message.reply(
            f"✅ نام ثبت شد: **{name}**\n\n"
            f"⏱️ حالا زمان یادآوری را به **دقیقه** وارد کنید:\n"
            f"(مثلاً: 5 برای ۵ دقیقه، 60 برای ۱ ساعت)"
        )
    
    # دریافت زمان
    elif user_states[user_id_str]["step"] == "waiting_time":
        try:
            time_minutes = int(text)
            if time_minutes < 1:
                await message.reply("❌ زمان باید حداقل ۱ دقیقه باشد. دوباره تلاش کنید:")
                return
            if time_minutes > 10080:  # حداکثر یک هفته
                await message.reply("❌ زمان نباید بیشتر از ۱۰۰۸۰ دقیقه (یک هفته) باشد.")
                return
            
            name = user_states[user_id_str]["data"]["name"]
            
            # ایجاد آیدی یکتا برای تسک
            task_id = str(len(tasks.get(user_id_str, {})) + 1)
            
            # ذخیره تسک
            if user_id_str not in tasks:
                tasks[user_id_str] = {}
            tasks[user_id_str][task_id] = {
                "name": name,
                "time": time_minutes
            }
            
            # ریست وضعیت
            user_states[user_id_str] = {"step": "idle"}
            save_data(data)
            
            # فرمت زمان قابل خواندن
            if time_minutes < 60:
                time_str = f"{time_minutes} دقیقه"
            elif time_minutes == 60:
                time_str = "۱ ساعت"
            elif time_minutes < 1440:
                time_str = f"{time_minutes // 60} ساعت و {time_minutes % 60} دقیقه"
            else:
                days = time_minutes // 1440
                hours = (time_minutes % 1440) // 60
                time_str = f"{days} روز و {hours} ساعت"
            
            await message.reply(
                f"✅ **تسک با موفقیت ایجاد شد!**\n\n"
                f"🆔 آیدی: `{task_id}`\n"
                f"📝 فعالیت: {name}\n"
                f"⏱️ زمان: {time_str}\n\n"
                f"🔔 در زمان مشخص شده یادآوری دریافت خواهید کرد."
            )
            
            # شروع تایمر در پس‌زمینه
            create_task(set_timeout(user_id, task_id, name, time_minutes, message))
            
        except ValueError:
            await message.reply("❌ لطفاً فقط عدد وارد کنید. دوباره تلاش کنید:")
    
    # پیام پیش‌فرض
    else:
        if user_states[user_id_str]["step"] == "idle":
            await message.reply(
                "🤔 دستور ناشناخته!\n\n"
                "برای شروع: /start\n"
                "راهنما: /help"
            )

# ============================================
# اجرای ربات
# ============================================
print("🤖 ربات شروع به کار کرد...")
bot.run()