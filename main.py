import discord
from discord.ext import commands
import yt_dlp
import os

# FFmpeg'in yüklü olduğundan emin olmak için
discord.opus.is_loaded()

# Secrets'tan token'ı alıyoruz
TOKEN = os.getenv('DISCORD_TOKEN')

# Bot ayarları, intents (niyetler) ve komut ön eki
intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

# Bu kısım, Replit'teki hafıza sorununu çözmek için
# sadece en iyi kalitede ses akışını indirmek üzere ayarlandı.
ydl_opts = {
    'format': 'bestaudio/best',
    'noplaylist': 'True',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'ignoreerrors': True,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'ytsearch',
}

@bot.event
async def on_ready():
    print(f'Botunuz {bot.user.name} olarak giriş yaptı!')
    print('Komutlarınızı kullanmaya başlayabilirsiniz.')

@bot.command(name='çal', help='YouTube linkinden veya arama teriminden müzik çalar.')
async def play(ctx, *, url):
    # Kullanıcının ses kanalında olup olmadığını kontrol et
    if not ctx.message.author.voice:
        await ctx.send(f'{ctx.author.name}, bir ses kanalında değil.')
        return

    channel = ctx.message.author.voice.channel
    voice_client = ctx.voice_client

    # Eğer bot zaten bir ses kanalındaysa, o kanala geçsin
    if voice_client is not None:
        await voice_client.move_to(channel)
    # Eğer bot ses kanalında değilse, kanala bağlansın
    else:
        voice_client = await channel.connect()

    # Eğer bot zaten bir şey çalıyorsa durdur
    if voice_client.is_playing():
        voice_client.stop()

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            if 'entries' in info:
                # Oynatma listesi veya arama sonucuysa ilkini al
                info = info['entries'][0]

            source = info['url']
            title = info.get('title', 'Bilinmeyen Şarkı')

            voice_client.play(discord.FFmpegPCMAudio(source, before_options='-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5'))
            await ctx.send(f"Şimdi çalıyor: **{title}**")

        except Exception as e:
            await ctx.send(f'Müzik çalınırken bir hata oluştu: {e}')

@bot.command(name='ayrıl', help='Botu ses kanalından çıkarır.')
async def leave(ctx):
    if ctx.voice_client:
        await ctx.guild.voice_client.disconnect()
        await ctx.send("Ses kanalından ayrıldım.")
    else:
        await ctx.send("Ben zaten bir ses kanalında değilim.")

# Botu çalıştıran satır en sonda olmalı
bot.run(TOKEN)