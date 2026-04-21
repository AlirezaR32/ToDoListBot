# ============================================
# مدیریت تسک‌های زمان‌بندی شده
# ============================================
from asyncio import sleep
from Data import save_data

async def set_timeout(user_id, task_id, name, time_minutes, message, tasks, data):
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
            f"⏰ *یادآوری!*\n\n"
            f"📝 فعالیت: {name}\n"
            f"⏱️ زمان تعیین شده: {time_minutes} دقیقه\n\n"
            f"این تسک انجام شد؟ برای حذف: /delete{task_id}"
        )
        
        # حذف خودکار بعد از اطلاع‌رسانی
        # if str(user_id) in tasks and task_id in tasks[str(user_id)]:
        #     del tasks[str(user_id)][task_id]
        #     save_data(data)
            
    except Exception as e:
        print(f"Error in set_timeout: {e}")
