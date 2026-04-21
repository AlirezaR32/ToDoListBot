from Data import save_data


async def cancel_task(user_states, user_id_str, data, message):
    if user_states[user_id_str]["step"] != "idle":
        user_states[user_id_str] = {"step": "idle"}
        save_data(data)
        await message.reply("❌ عملیات جاری لغو شد.")
    else:
        await message.reply("ℹ️ هیچ عملیاتی در حال انجام نیست.")
        
async def delete_tast(user_id_str, tasks, task_id, data, message):
    if user_id_str in tasks and task_id in tasks[user_id_str]:
        task_name = tasks[user_id_str][task_id]["name"]
        del tasks[user_id_str][task_id]
        save_data(data)
        await message.reply(f"✅ تسک «{task_name}» حذف شد.")
    else:
        await message.reply("❌ تسکی با این آیدی یافت نشد.")