import discord
from discord.ext import commands
import os

# TOKEN aus Environment Variable holen
TOKEN = os.environ.get("TOKEN")
if TOKEN is None:
    raise ValueError("❌ Environment Variable TOKEN ist nicht gesetzt!")

# Intents für Nachrichten & Threads
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Channel-ID für Aufträge (ersetze durch deine echte Channel-ID)
AUFTRAG_CHANNEL_ID = 1455614911546658838  # z. B. #farm-aufträge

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
        menge_str, item_name = part.split(" ", 1)
        try:
            menge = int(menge_str)
        except ValueError:
            await ctx.send(f"❌ Menge muss eine Zahl sein: `{menge_str}`")
            return
        item_list.append((menge, item_name.strip()))

    # Embed für Auftrag im Channel
    embed = discord.Embed(
        title=f"🌾 Auftrag von {ctx.author.display_name}",
        color=discord.Color.green()
    )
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

# Bot starten
bot.run(TOKEN)
