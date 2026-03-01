import discord
from discord.ext import commands

import config

TARGET_USER_ID = 702473604616421476
intents = discord.Intents.default()

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    try:
        user = await bot.fetch_user(TARGET_USER_ID)
        await user.send("The enrollment bot is now online.")
        print(f"Sent startup DM to user {TARGET_USER_ID}")
    except discord.Forbidden:
        print(f"Cannot DM user {TARGET_USER_ID}: DMs disabled or bot blocked")
    except discord.HTTPException as e:
        print(f"Failed to send DM: {e}")


def main():
    bot.run(config.BOT_TOKEN)


if __name__ == "__main__":
    main()
