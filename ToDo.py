from balethon import Client # type: ignore
from asyncio import sleep, create_task
from Timeout import set_timeout
from balethon.objects import InlineKeyboard # type: ignore
from Data import save_data, load_data
# ============================================
# راه‌اندازی ربات
# ============================================
BOT_TOKEN = "620908832:ymz2iJ7iBhcF7uXvS1MP6FpDa_-RMjZz-3Y"
bot = Client(BOT_TOKEN)


# بارگذاری اولیه
data = load_data()
user_states = data["user_states"]
tasks = data["tasks"]  # {user_id: {task_id: {"name": ..., "time": ..., "remaining": ...}}}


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
            "👋 *به ربات یادآوری خوش آمدید!*\n\n"
            "📌 *دستورات:*\n"
            "/new - ایجاد تسک جدید\n"
            "/list - لیست تسک‌های فعال\n"
            "/delete [id] - حذف تسک\n"
            "/cancel - لغو عملیات جاری\n"
            "/help - راهنما\n"
        )
    
    # /help - راهنما
    elif text == "/help":
        await message.reply(
            "📖 *راهنمای استفاده:*\n\n"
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
            msg = "📋 *تسک‌های فعال شما:*\n\n"
            keyboard_rows = []
            for task_id, task_data in tasks[user_id_str].items():
                msg += f"🆔 {task_id}\n"
                msg += f"   📝 {task_data['name']}\n"
                msg += f"   ⏱️ {task_data['time']} دقیقه\n\n"
                
                button_text = f"{task_data['name']} - {task_data['time']}دقیقه"
                keyboard_rows.append([(button_text, f"task_{task_id}")])
            msg += "\n💡 برای حذف: /delete [id]"
                

            # ساخت کیبورد
            keyboard = InlineKeyboard(*keyboard_rows)
            print (keyboard)
            await message.reply(msg, keyboard)
            
            
    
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
        await message.reply("🆕 *تسک جدید*\n\n"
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
            f"✅ نام ثبت شد: *{name}*\n\n"
            f"⏱️ حالا زمان یادآوری را به *دقیقه* وارد کنید:\n"
            f"(مثلاً: 5 برای ۵ دقیقه، 60 برای ۱ ساعت\n یا 0 بدون یاداوری)"
        )
    
    # دریافت زمان
    elif user_states[user_id_str]["step"] == "waiting_time":
        try:
            time_minutes = int(text)
            if time_minutes == 0:
                await message.reply("بدون یادآوری")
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
            
            
            msg = f"✅ *تسک ایجاد شد!*\n\n"
            msg += f"🆔 آیدی: `{task_id}`\n"
            msg += f"📝 فعالیت: {name}\n"
            if time_minutes != 0:
                msg += f"⏱️ زمان: {time_str}\n\n"
                msg += f"🔔 یادآوری دریافت خواهید کرد."
            else:
                msg += f"⏱️ بدون یادآور"

            await message.reply(msg)
            
            # شروع تایمر در پس‌زمینه
            if time_minutes != 0 :
                create_task(set_timeout(user_id, task_id, name, time_minutes, message, tasks, data))
            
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
print("🤖 Bot is running...")
bot.run()