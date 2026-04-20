from Data import save_data


async def cancel_task(user_states, user_id_str, data, message):
            if user_states[user_id_str]["step"] != "idle":
                user_states[user_id_str] = {"step": "idle"}
                save_data(data)
                await message.reply("❌ عملیات جاری لغو شد.")
            else:
                await message.reply("ℹ️ هیچ عملیاتی در حال انجام نیست.")
        