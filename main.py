import discord
from discord.ext import commands
import random
import asyncio
import datetime
import yt_dlp
import os
from flask import Flask
from threading import Thread

# ============================================================

# KEEP ALIVE (pour Replit + UptimeRobot)

# ============================================================

app = Flask("")

@app.route("/")
def home():
    return "✅ Bot en ligne !"

def run():
    app.run(host="0.0.0.0", port=8080)

Thread(target=run).start()

# ============================================================

# CONFIG

# ============================================================

TOKEN = os.environ.get("TOKEN")  # Mets ton token dans Secrets (🔒) sur Replit
PREFIX = "!"

# ============================================================

# SETUP

# ============================================================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)
bot.remove_command("help")

warnings = {}
queue = []
current_volume = 0.5
start_time = datetime.datetime.utcnow()

YDL_OPTS = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'no_warnings': True,
    'extractor_args': {'youtube': {'skip': ['dash', 'hls']}},
    'js_runtimes': 'deno',
}



FFMPEG_OPTS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn',
    'executable': '/nix/store/15alrig3q4xjwfc3rbnsgj4bj29zn6ww-ffmpeg-7.1.1-bin/bin/ffmpeg'
}


# ============================================================

# EVENTS

# ============================================================

@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching, name=f"{PREFIX}help"))
    print(f"✅ Connecté en tant que {bot.user} ({bot.user.id})")

@bot.event
async def on_member_join(member):
    channel = discord.utils.get(member.guild.text_channels, name="général")
    if channel:
        embed = discord.Embed(
            title="👋 Bienvenue !",
            description=f"Bienvenue sur **{member.guild.name}**, {member.mention} !",
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        await channel.send(embed=embed)

@bot.event
async def on_member_remove(member):
    channel = discord.utils.get(member.guild.text_channels, name="général")
    if channel:
        await channel.send(f"👋 **{member.name}** a quitté le serveur.")

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Tu n'as pas la permission d'utiliser cette commande.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Argument manquant. Utilise `{PREFIX}help` pour voir l'usage.")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        await ctx.send(f"❌ Erreur : `{error}`")

# ============================================================

# HELP

# ============================================================

@bot.command()
async def help(ctx):
    embed = discord.Embed(title="📖 Aide du Bot", color=discord.Color.blurple())
    embed.add_field(name="🛡️ Modération", value=(
        "`!kick @user [raison]` — Expulser\n"
        "`!ban @user [raison]` — Bannir\n"
        "`!unban user#0000` — Débannir\n"
        "`!mute @user [durée min]` — Muter\n"
        "`!unmute @user` — Démuter\n"
        "`!clear [nombre]` — Supprimer des messages\n"
        "`!slowmode [secondes]` — Mode lent\n"
        "`!lock` / `!unlock` — Verrouiller un salon\n"
        "`!warn @user [raison]` — Avertir\n"
        "`!warnings @user` — Voir les avertissements"
    ), inline=False)
    embed.add_field(name="🎵 Musique", value=(
        "`!join` — Rejoindre ton salon vocal\n"
        "`!play [url/nom]` — Jouer une musique YouTube\n"
        "`!pause` / `!resume` — Pause / Reprendre\n"
        "`!skip` — Passer à la suivante\n"
        "`!queue` — Voir la file d'attente\n"
        "`!stop` — Stopper et quitter\n"
        "`!volume [0-100]` — Régler le volume"
    ), inline=False)
    embed.add_field(name="🎮 Jeux", value=(
        "`!coinflip` — Pile ou face\n"
        "`!dice [faces]` — Lancer un dé\n"
        "`!rps [pierre/feuille/ciseaux]` — Pierre-Feuille-Ciseaux\n"
        "`!8ball [question]` — Boule magique\n"
        "`!guess` — Devine le nombre\n"
        "`!trivia` — Question culture générale"
    ), inline=False)
    embed.add_field(name="🔧 Utilitaires", value=(
        "`!serverinfo` — Infos du serveur\n"
        "`!userinfo [@user]` — Infos d'un utilisateur\n"
        "`!avatar [@user]` — Avatar d'un utilisateur\n"
        "`!ping` — Latence du bot\n"
        "`!uptime` — Temps de fonctionnement\n"
        "`!poll [question]` — Créer un sondage\n"
        "`!calc [expression]` — Calculatrice\n"
        "`!remind [min] [message]` — Rappel"
    ), inline=False)
    embed.set_footer(text=f"Préfixe : {PREFIX}")
    await ctx.send(embed=embed)

# ============================================================

# MODÉRATION

# ============================================================

@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason="Aucune raison"):
    await member.kick(reason=reason)
    await ctx.send(f"✅ **{member}** a été expulsé. Raison : {reason}")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="Aucune raison"):
    await member.ban(reason=reason)
    await ctx.send(f"✅ **{member}** a été banni. Raison : {reason}")

@bot.command()
@commands.has_permissions(ban_members=True)
async def unban(ctx, *, member_name):
    bans = [entry async for entry in ctx.guild.bans()]
    for ban_entry in bans:
        if str(ban_entry.user) == member_name:
            await ctx.guild.unban(ban_entry.user)
            return await ctx.send(f"✅ **{ban_entry.user}** a été débanni.")
    await ctx.send("❌ Utilisateur introuvable dans les bans.")

@bot.command()
@commands.has_permissions(manage_roles=True)
async def mute(ctx, member: discord.Member, duration: int = 10):
    muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
    if not muted_role:
        muted_role = await ctx.guild.create_role(name="Muted")
        for channel in ctx.guild.channels:
            await channel.set_permissions(muted_role, send_messages=False, speak=False)
    await member.add_roles(muted_role)
    await ctx.send(f"🔇 **{member}** muté pour {duration} minute(s).")
    await asyncio.sleep(duration * 60)
    if muted_role in member.roles:
        await member.remove_roles(muted_role)
        await ctx.send(f"🔊 **{member}** a été démuté automatiquement.")

@bot.command()
@commands.has_permissions(manage_roles=True)
async def unmute(ctx, member: discord.Member):
    muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
    if muted_role and muted_role in member.roles:
        await member.remove_roles(muted_role)
        await ctx.send(f"🔊 **{member}** a été démuté.")
    else:
        await ctx.send("❌ Ce membre n'est pas muté.")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 5):
    deleted = await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f"✅ {len(deleted) - 1} message(s) supprimé(s).")
    await asyncio.sleep(3)
    await msg.delete()

@bot.command()
@commands.has_permissions(manage_channels=True)
async def slowmode(ctx, seconds: int = 0):
    await ctx.channel.edit(slowmode_delay=seconds)
    await ctx.send(f"⏱️ Mode lent réglé à {seconds} seconde(s).")

@bot.command()
@commands.has_permissions(manage_channels=True)
async def lock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
    await ctx.send("🔒 Salon verrouillé.")

@bot.command()
@commands.has_permissions(manage_channels=True)
async def unlock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
    await ctx.send("🔓 Salon déverrouillé.")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def warn(ctx, member: discord.Member, *, reason="Aucune raison"):
    uid = str(member.id)
    if uid not in warnings:
        warnings[uid] = []
    warnings[uid].append(reason)
    count = len(warnings[uid])
    await ctx.send(f"⚠️ **{member}** averti ({count} avertissement(s)). Raison : {reason}")
    if count >= 3:
        await ctx.send(f"🚨 **{member}** a atteint {count} avertissements !")

@bot.command(name="warnings")
@commands.has_permissions(manage_messages=True)
async def show_warnings(ctx, member: discord.Member):
    uid = str(member.id)
    w = warnings.get(uid, [])
    if not w:
        return await ctx.send(f"✅ **{member}** n'a aucun avertissement.")
    embed = discord.Embed(title=f"⚠️ Avertissements de {member}", color=discord.Color.orange())
    for i, r in enumerate(w, 1):
        embed.add_field(name=f"#{i}", value=r, inline=False)
    await ctx.send(embed=embed)

# ============================================================

# MUSIQUE

# ============================================================

async def play_next(ctx):
    if queue:
        url, title = queue.pop(0)
        source = discord.FFmpegPCMAudio(url, **FFMPEG_OPTS)
        transformed = discord.PCMVolumeTransformer(source, volume=current_volume)
        ctx.voice_client.play(
            transformed,
            after=lambda e: asyncio.run_coroutine_threadsafe(play_next(ctx), bot.loop)
        )
        await ctx.send(f"🎵 Suivant : **{title}**")

@bot.command()
async def join(ctx):
    if not ctx.author.voice:
        return await ctx.send("❌ Tu dois être dans un salon vocal.")
    if ctx.voice_client:
        return await ctx.send("❌ Je suis déjà dans un salon vocal.")
    await ctx.author.voice.channel.connect()
    await ctx.send("✅ Connecté au salon vocal !")

@bot.command()
async def play(ctx, *, query):
    if not ctx.author.voice:
        return await ctx.send("❌ Tu dois être dans un salon vocal.")
    if not ctx.voice_client:
        await ctx.author.voice.channel.connect()

    async with ctx.typing():
        try:
            with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
                search = query if query.startswith("http") else f"ytsearch:{query}"
                info = ydl.extract_info(search, download=False)
                if 'entries' in info:
                    info = info['entries'][0]
                url = info['url']
                title = info.get('title', 'Musique inconnue')
        except Exception as e:
            return await ctx.send(f"❌ Impossible de charger la musique : `{e}`")

    if ctx.voice_client.is_playing() or ctx.voice_client.is_paused():
        queue.append((url, title))
        await ctx.send(f"➕ Ajouté à la file : **{title}**")
    else:
        source = discord.FFmpegPCMAudio(url, **FFMPEG_OPTS)
        transformed = discord.PCMVolumeTransformer(source, volume=current_volume)
        ctx.voice_client.play(
            transformed,
            after=lambda e: asyncio.run_coroutine_threadsafe(play_next(ctx), bot.loop)
        )
        await ctx.send(f"🎵 En lecture : **{title}**")

@bot.command()
async def pause(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.pause()
        await ctx.send("⏸️ Musique en pause.")
    else:
        await ctx.send("❌ Aucune musique en lecture.")

@bot.command()
async def resume(ctx):
    if ctx.voice_client and ctx.voice_client.is_paused():
        ctx.voice_client.resume()
        await ctx.send("▶️ Musique reprise.")
    else:
        await ctx.send("❌ La musique n'est pas en pause.")

@bot.command()
async def skip(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.stop()
        await ctx.send("⏭️ Musique passée.")
    else:
        await ctx.send("❌ Aucune musique en lecture.")

@bot.command(name="queue")
async def show_queue(ctx):
    if not queue:
        return await ctx.send("📭 La file d'attente est vide.")
    embed = discord.Embed(title="🎵 File d'attente", color=discord.Color.blurple())
    for i, (_, title) in enumerate(queue, 1):
        embed.add_field(name=f"#{i}", value=title, inline=False)
    await ctx.send(embed=embed)

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        queue.clear()
        ctx.voice_client.stop()
        await ctx.voice_client.disconnect()
        await ctx.send("⏹️ Musique stoppée et bot déconnecté.")
    else:
        await ctx.send("❌ Je ne suis pas dans un salon vocal.")

@bot.command()
async def volume(ctx, vol: int):
    global current_volume
    if not 0 <= vol <= 100:
        return await ctx.send("❌ Volume entre 0 et 100.")
    current_volume = vol / 100
    if ctx.voice_client and isinstance(ctx.voice_client.source, discord.PCMVolumeTransformer):
        ctx.voice_client.source.volume = current_volume
    await ctx.send(f"🔊 Volume réglé à {vol}%.")

# ============================================================

# JEUX

# ============================================================

@bot.command()
async def coinflip(ctx):
    result = random.choice(["Pile 🪙", "Face 🦅"])
    await ctx.send(f"🪙 Résultat : **{result}**")

@bot.command()
async def dice(ctx, faces: int = 6):
    if faces < 2:
        return await ctx.send("❌ Le dé doit avoir au moins 2 faces.")
    result = random.randint(1, faces)
    await ctx.send(f"🎲 Dé à {faces} faces : **{result}**")

@bot.command()
async def rps(ctx, choix: str):
    options = ["pierre", "feuille", "ciseaux"]
    choix = choix.lower()
    if choix not in options:
        return await ctx.send("❌ Choisis entre `pierre`, `feuille` ou `ciseaux`.")
    bot_choix = random.choice(options)
    if choix == bot_choix:
        result = "Égalité 🤝"
    elif (choix == "pierre" and bot_choix == "ciseaux") or \
         (choix == "feuille" and bot_choix == "pierre") or \
         (choix == "ciseaux" and bot_choix == "feuille"):
        result = "Tu as gagné ! 🏆"
    else:
        result = "J'ai gagné ! 🤖"
    await ctx.send(f"Tu : **{choix}** | Moi : **{bot_choix}** → {result}")

@bot.command(name="8ball")
async def eightball(ctx, *, question):
    reponses = [
        "Oui, absolument ! ✅", "Non, certainement pas. ❌",
        "Peut-être… 🤔", "Les signes pointent vers oui. 🔮",
        "Je ne peux pas te le dire maintenant. 🌀",
        "Concentre-toi et redemande. 🎱", "Sans aucun doute ! 💯",
        "Mes sources disent non. ⛔", "C'est très probable. 📈",
        "Outlook pas bon. 📉"
    ]
    await ctx.send(f"🎱 **{random.choice(reponses)}**")

@bot.command()
async def guess(ctx):
    number = random.randint(1, 100)
    await ctx.send("🎮 J'ai choisi un nombre entre 1 et 100. Tu as 5 essais !")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.isdigit()

    for i in range(5):
        try:
            msg = await bot.wait_for("message", check=check, timeout=30.0)
            guess_num = int(msg.content)
            if guess_num == number:
                return await ctx.send(f"🏆 Bravo ! C'était bien **{number}** !")
            elif guess_num < number:
                await ctx.send(f"📈 Trop petit ! ({4 - i} essai(s) restant(s))")
            else:
                await ctx.send(f"📉 Trop grand ! ({4 - i} essai(s) restant(s))")
        except asyncio.TimeoutError:
            return await ctx.send(f"⏰ Temps écoulé ! C'était **{number}**.")
    await ctx.send(f"❌ Raté ! C'était **{number}**.")

@bot.command()
async def trivia(ctx):
    questions = [
        ("Quelle est la capitale de la France ?", "paris"),
        ("Combien font 7 x 8 ?", "56"),
        ("Quel est le plus grand océan ?", "pacifique"),
        ("En quelle année a eu lieu la Révolution française ?", "1789"),
        ("Quel est l'élément chimique de symbole O ?", "oxygène"),
        ("Combien de continents y a-t-il sur Terre ?", "7"),
        ("Quelle est la planète la plus proche du Soleil ?", "mercure"),
        ("Qui a peint la Joconde ?", "léonard de vinci"),
    ]
    q, a = random.choice(questions)
    await ctx.send(f"❓ **{q}** (30 secondes)")

    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel

    try:
        msg = await bot.wait_for("message", check=check, timeout=30.0)
        if msg.content.lower().strip() == a:
            await ctx.send(f"✅ Bonne réponse ! C'était bien **{a}**.")
        else:
            await ctx.send(f"❌ Mauvaise réponse. C'était **{a}**.")
    except asyncio.TimeoutError:
        await ctx.send(f"⏰ Temps écoulé ! La réponse était **{a}**.")

# ============================================================

# UTILITAIRES

# ============================================================

@bot.command()
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong ! Latence : **{latency}ms**")

@bot.command()
async def uptime(ctx):
    delta = datetime.datetime.utcnow() - start_time
    hours, rem = divmod(int(delta.total_seconds()), 3600)
    minutes, seconds = divmod(rem, 60)
    await ctx.send(f"⏱️ Uptime : **{hours}h {minutes}m {seconds}s**")

@bot.command()
async def serverinfo(ctx):
    g = ctx.guild
    embed = discord.Embed(title=f"📊 {g.name}", color=discord.Color.blurple())
    embed.add_field(name="👑 Propriétaire", value=str(g.owner))
    embed.add_field(name="👥 Membres", value=g.member_count)
    embed.add_field(name="💬 Salons", value=len(g.channels))
    embed.add_field(name="🎭 Rôles", value=len(g.roles))
    embed.add_field(name="📅 Créé le", value=g.created_at.strftime("%d/%m/%Y"))
    embed.add_field(name="🆔 ID", value=g.id)
    if g.icon:
        embed.set_thumbnail(url=g.icon.url)
    await ctx.send(embed=embed)

@bot.command()
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"👤 {member}", color=discord.Color.green())
    embed.add_field(name="🆔 ID", value=member.id)
    embed.add_field(name="📅 Compte créé", value=member.created_at.strftime("%d/%m/%Y"))
    embed.add_field(name="📥 A rejoint le", value=member.joined_at.strftime("%d/%m/%Y"))
    embed.add_field(name="🎭 Rôle principal", value=member.top_role.mention)
    embed.add_field(name="🤖 Bot", value="Oui" if member.bot else "Non")
    embed.set_thumbnail(url=member.display_avatar.url)
    await ctx.send(embed=embed)

@bot.command()
async def avatar(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"🖼️ Avatar de {member}", color=discord.Color.purple())
    embed.set_image(url=member.display_avatar.url)
    await ctx.send(embed=embed)

@bot.command()
async def poll(ctx, *, question):
    embed = discord.Embed(title=f"📊 {question}", color=discord.Color.gold())
    embed.set_footer(text=f"Sondage par {ctx.author}")
    msg = await ctx.send(embed=embed)
    await msg.add_reaction("✅")
    await msg.add_reaction("❌")
    await msg.add_reaction("🤷")

@bot.command()
async def calc(ctx, *, expression):
    try:
        allowed = set("0123456789+-*/()., ")
        if not all(c in allowed for c in expression):
            raise ValueError("Caractères invalides.")
        result = eval(expression)
        await ctx.send(f"🧮 `{expression}` = **{result}**")
    except Exception:
        await ctx.send("❌ Expression invalide. Ex : `!calc 5 * (3 + 2)`")

@bot.command()
async def remind(ctx, minutes: int, *, message):
    await ctx.send(f"⏰ Rappel dans **{minutes} minute(s)** : {message}")
    await asyncio.sleep(minutes * 60)
    try:
        await ctx.author.send(f"⏰ Rappel : **{message}**")
    except discord.Forbidden:
        await ctx.send(f"🔔 {ctx.author.mention} Rappel : **{message}**")

# ============================================================

# LANCEMENT

# ============================================================

if not TOKEN:
    print("❌ TOKEN introuvable ! Ajoute-le dans Secrets sur Replit.")
else:
    bot.run(TOKEN)
