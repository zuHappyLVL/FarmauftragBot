import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.environ.get("TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

AUFTRAG_CHANNEL_ID = 1455614911546658838  # #farm-aufträge

@bot.command()
async def auftrag(ctx, *, items: str):
    """
    Erstelle einen neuen Auftrag mit mehreren Items.
    Beispiel:
    !auftrag 12 Eisen, 6 Kartoffeln, 7 Diamanten
    """
    channel = bot.get_channel(AUFTRAG_CHANNEL_ID)
    if channel is None:
        await ctx.send("❌ Auftrag-Channel nicht gefunden.")
        return

    # Parse Items: "12 Eisen, 6 Kartoffeln" → Liste von (Menge, Item)
    item_list = []
    for part in items.split(","):
        part = part.strip()
        if " " not in part:
            await ctx.send(f"❌ Ungültiges Format: `{part}`. Nutze: !auftrag 12 Eisen, 6 Kartoffeln")
            return
        menge, item_name = part.split(" ", 1)
        item_list.append((menge.strip(), item_name.strip()))

    # Embed für Auftrag im Channel
    embed = discord.Embed(title=f"🌾 Auftrag von {ctx.author.display_name}", color=discord.Color.green())
    embed.add_field(name="Erstellt von", value=ctx.author.mention, inline=False)
    item_text = "\n".join([f"{menge} × {item}" for menge, item in item_list])
    embed.add_field(name="Items", value=item_text, inline=False)
    embed.set_footer(text="Ein Thread wurde für diesen Auftrag erstellt.")

    # Nachricht im Channel posten
    message = await channel.send(embed=embed)

    # Prüfen, ob Bot Threads erstellen darf
    permissions = channel.permissions_for(ctx.guild.me)
    if not permissions.create_public_threads:
        await ctx.send("⚠️ Der Bot hat keine Berechtigung, Threads zu erstellen.")
        return

    # Thread erstellen
    thread_name = f"{ctx.author.display_name} - Auftrag"
    thread = await channel.create_thread(
        name=thread_name,
        type=discord.ChannelType.public_thread,
        message=message
    )

    # Startnachricht im Thread: Liste aller Items
    thread_message = "**Hier könnt ihr den Auftrag besprechen:**\n"
    thread_message += "\n".join([f"{menge} × {item}" for menge, item in item_list])
    await thread.send(thread_message)

   
@bot.event
async def on_ready():
    print(f"✅ Bot online als {bot.user}")

bot.run(TOKEN)
