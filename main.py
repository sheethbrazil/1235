import discord
from discord.ext import commands
from discord import app_commands
import asyncio

# ==========================================================
# ⚙️ إعدادات السيرفر المدمجة (تعديل مباشر هنا)
# ==========================================================
CONFIG = {
    "token": "ضع_توكن_البوت_هنا",  # ضع توكن البوت الخاص بك هنا
    "guildId": 1502544868931796992,
    "welcomeChannel": 0,  # ضع أيدي روم الترحيب هنا (رقم بدون علامات تنصيص)
    "logChannel": 1504993967337504888,
    "resultsChannel": 1504998396363149392,
    "interviewVoice": 1504982024333557840,
    "adminRole": 1503367681099825164,
    "acceptedRole": 1502613512864927924,
    "autoRoles": [
        1505020859666923520,  # Server
        1505021164995739841,  # Live
        1505020597892026438,  # Giveaway
        1505021496647483623,  # Ajr
        1502547563839098900,  # رتبة الجميع 1
        1502584969535684689   # رتبة الجميع 2
    ],
    "notifyRoles": {
        "server": 1505020859666923520,
        "live": 1505021164995739841,
        "giveaway": 1505020597892026438,
        "ajr": 1505021496647483623
    },
    "images": {
        "logo": "https://i.postimg.cc/gkZ8dBBw/Gemini-Generated-Image-5i9wk55i9wk55i9w-(1).png",
        "banner": "https://i.postimg.cc/BnRtQxtC/unwatermarked-Gemini-Generated-Image-kjk4nlkjk4nlkjk4.png",
        "wait": "https://i.postimg.cc/DfJ3vqQT/copyright-wait.png",
        "success": "https://i.postimg.cc/dVGf763b/copyright-success.png"
    },
    "color": 0x2b2d31  # اللون الرمادي الفخم المتناسق مع الشعار
}

# إعداد البوت
class VantaBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.all())
        self.ticket_count = 0

    async def setup_hook(self):
        # تسجيل مجموعة أمر /start ask
        self.tree.add_command(start_group)
        await self.tree.sync(guild=discord.Object(id=CONFIG["guildId"]))
        print(f"✅ Logged in as {self.user} and Slash Commands Synced to Guild!")

bot = VantaBot()

# ==========================================
# 1. مجموعة أمر التقديم (/start ask)
# ==========================================
start_group = app_commands.Group(name="start", description="أوامر بدء الأنظمة الآلية")

@start_group.command(name="ask", description="بدء المقابلة الآلية داخل التكت")
async def ask(interaction: discord.Interaction):
    await interaction.response.send_message("** السلام عليكم انا ذكاء اصطناعي بأسألك أسئلة جاوبها بكل صدق وأمانة **")

    questions = [
        "عرفنا بنفسك.", "كم عمرك؟", "كم عدد متابعينك؟", "هل أنت استريمر أو صانع محتوى؟", "وين تنشر محتواك؟",
        "كم بث تقدر تبث بالأسبوع أو كم مقطع تنزل؟", "كيف عرفت VANTA؟", "هل قد دخلت كلان سابق؟ اذكره.", "كيف بتفيد VANTA؟", "اقنعنا ليش نختارك بالذات?"
    ]
    answers = []

    def check(m):
        return m.author == interaction.user and m.channel == interaction.channel

    for i, q in enumerate(questions):
        await interaction.channel.send(f"**{i+1}- {q}**")
        try:
            msg = await bot.wait_for('message', check=check, timeout=300.0)
            answers.append({"q": q, "a": msg.content})
        except asyncio.TimeoutError:
            return await interaction.channel.send("❌ انتهى وقت الإجابة، يرجى إعادة المحاولة بكتابة الأمر مجدداً.")

    # إرسال النتائج لروم الإدارة بالإمبد المرتب والشعار فوق يمين
    results_embed = discord.Embed(title="طلب انضمام جديد - VANTA", color=CONFIG["color"])
    results_embed.set_thumbnail(url=CONFIG["images"]["logo"])
    results_embed.set_author(name=str(interaction.user), icon_url=interaction.user.display_avatar.url)
    
    for ans in answers:
        results_embed.add_field(name=ans["q"], value=ans["a"], inline=False)

    res_view = discord.ui.View(timeout=None)
    res_view.add_item(discord.ui.Button(label="قبول ✅", style=discord.ButtonStyle.success, custom_id=f"accept_{interaction.user.id}"))
    res_view.add_item(discord.ui.Button(label="رفض ❌", style=discord.ButtonStyle.danger, custom_id=f"reject_{interaction.user.id}"))

    res_chan = bot.get_channel(CONFIG["resultsChannel"])
    if res_chan:
        await res_chan.send(embed=results_embed, view=res_view)
    
    await interaction.channel.send("✅ تم إرسال إجاباتك للإدارة، انتظر الرد.")

# ==========================================
# 2. نظام الترحيب والرتب التلقائية
# ==========================================
@bot.event
async def on_member_join(member):
    # إعطاء كافة الرتب التلقائية (الأربعة السابقة + رتبتي الجميع الجديدة)
    roles_to_add = [member.guild.get_role(role_id) for role_id in CONFIG["autoRoles"] if member.guild.get_role(role_id)]
    if roles_to_add:
        try:
            await member.add_roles(*roles_to_add)
        except Exception as e:
            print(f"Error auto-assigning roles: {e}")

    # إرسال الترحيب الرمادي الفخم
    channel = member.guild.get_channel(CONFIG["welcomeChannel"])
    if channel:
        embed = discord.Embed(
            title="VANTA - Welcome! 🤍",
            description=f"مرحبًا بك في سيرفر **VANTA**، نتمنى أن تستمتع بوقتك معنا 🤍\nيرجى منك إلقاء نظرة على الرومات لمعرفة كل ما يخص السيرفر ✨\n\n**أنت العضو رقم:** {member.guild.member_count} 🌐",
            color=CONFIG["color"]
        )
        embed.set_thumbnail(url=CONFIG["images"]["logo"])
        embed.set_footer(text="VANTA Community")
        await channel.send(content=f"👥 <@{member.id}>", embed=embed)

# ==========================================
# 3. أمر إنشاء وإرسال البانلات (setup-panels)
# ==========================================
@bot.tree.command(name="setup-panels", description="إرسال جميع بانلات سيرفر VANTA")
@app_commands.default_permissions(administrator=True)
async def setup_panels(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)

    # بانل 1: ستارت اب الرئيسي
    start_embed = discord.Embed(title="VANTA - Start Up", description="نرحّب بانضمامكم إلى دسكورد مجتمع VANTA، ونتطلّع إلى مشاركاتكم القيّمة.\n\nيرجى من جميع الأعضاء قراءة القوانين بعناية لضمان بيئة آمنة وراقية يسودها الاحترام المتبادل.\n**تنويه:** أي مخالفة للقوانين أو إزعاج للأعضاء ستُقابَل بإجراءات إدارية للحفاظ على مجتمع منظم وخالٍ من المشاكل.\n\nولا تنسَ الحصول على رتب الإشعارات لتكون دائمًا على اطلاع بأحدث الفعاليات، التحديثات، والإعلانات الخاصة بالمجتمع!", color=CONFIG["color"])
    start_embed.set_thumbnail(url=CONFIG["images"]["logo"])
    start_embed.set_image(url=CONFIG["images"]["banner"])
    start_view = discord.ui.View(timeout=None)
    start_view.add_item(discord.ui.Button(label="Rules", style=discord.ButtonStyle.secondary, custom_id="show_rules"))
    start_view.add_item(discord.ui.Button(label="صلو على نبينا محمد 🌿", style=discord.ButtonStyle.success, disabled=True, custom_id="dummy_1"))
    await interaction.channel.send(embed=start_embed, view=start_view)

    # بانل 2: رتب الإشعارات
    notify_embed = discord.Embed(title="VANTA - Notify Roles", description="هنا يمكنك إدارة رتب المنشن الخاصة بك لتقليل التنبيهات غير الضرورية، وتسهيل تواصلك مع باقي أعضاء السيرفر بطريقة أسرع وأكثر تنظيمًا.\nباختيار رتب الإشعارات المناسبة لك، ستتلقى فقط التنبيهات المهمة التي تهمك، مما يجعل تجربتك على السيرفر أكثر راحة وفعالية.\n\nلاختيار الرتب التي ترغب بالحصول عليها، استخدم الزر الموجود أدناه.", color=CONFIG["color"])
    notify_embed.set_thumbnail(url=CONFIG["images"]["logo"])
    notify_embed.set_image(url=CONFIG["images"]["banner"])
    notify_view = discord.ui.View(timeout=None)
    notify_view.add_item(discord.ui.Button(label="📣 Server Notifications", style=discord.ButtonStyle.secondary, custom_id="role_server"))
    notify_view.add_item(discord.ui.Button(label="🎥 Live Notifications", style=discord.ButtonStyle.secondary, custom_id="role_live"))
    notify_view.add_item(discord.ui.Button(label="🎁 Giveaways Notifications", style=discord.ButtonStyle.secondary, custom_id="role_giveaway"))
    notify_view.add_item(discord.ui.Button(label="🌿 Ajr Notifications", style=discord.ButtonStyle.secondary, custom_id="role_ajr"))
    notify_view.add_item(discord.ui.Button(label="Add All Roles", style=discord.ButtonStyle.success, custom_id="role_all"))
    notify_view.add_item(discord.ui.Button(label="Remove All Roles", style=discord.ButtonStyle.danger, custom_id="role_none"))
    await interaction.channel.send(embed=notify_embed, view=notify_view)

    # بانل 3: الحسابات الرسمية
    acc_embed = discord.Embed(title="Vanta - Accounts", description="مرحبًا بك في القسم الخاص بوسائل التواصل الاجتماعية.\nنود أن نوضح أن منصاتنا الرسمية المتوفرة حاليًا هي:\n- youtube\n- instagram\n- tiktok\n- twitter\nيرجى الاعتماد فقط على هذه المنصات، وأي منصة أُخرى لا تُمثّلنا بشكل رسمي.", color=CONFIG["color"])
    acc_embed.set_thumbnail(url=CONFIG["images"]["logo"])
    acc_embed.set_image(url=CONFIG["images"]["banner"])
    acc_view = discord.ui.View(timeout=None)
    acc_view.add_item(discord.ui.Button(label="YouTube", url="https://www.youtube.com/@VANTAEsports-1", emoji=discord.PartialEmoji(name="youtube", id=1505024485483479060)))
    acc_view.add_item(discord.ui.Button(label="Instagram", url="https://www.instagram.com/vantaesports7/", emoji=discord.PartialEmoji(name="instagram", id=1505024687778824233)))
    acc_view.add_item(discord.ui.Button(label="TikTok", url="https://www.tiktok.com/@vantaesports6", emoji=discord.PartialEmoji(name="tiktok", id=1505024933523357806)))
    acc_view.add_item(discord.ui.Button(label="Twitter", url="https://x.com/VantaEspor46041", emoji=discord.PartialEmoji(name="twitter", id=1505025167649280181)))
    await interaction.channel.send(embed=acc_embed, view=acc_view)

    # بانل 4: التقديم والطلبات
    apply_embed = discord.Embed(title="VANTA - Applications", description="نحن نبحث دائماً عن المبدعين والمميزين ليكونوا جزءاً من عائلتنا.\nاضغط على الزر أدناه لفتح تذكرة تقديم جديدة وبدء المقابلة الآلية.", color=CONFIG["color"])
    apply_embed.set_thumbnail(url=CONFIG["images"]["logo"])
    apply_embed.set_image(url=CONFIG["images"]["banner"])
    apply_view = discord.ui.View(timeout=None)
    apply_view.add_item(discord.ui.Button(label="📨 تقديم عضو كلان", style=discord.ButtonStyle.primary, custom_id="apply_ticket"))
    await interaction.channel.send(embed=apply_embed, view=apply_view)

    await interaction.followup.send("✅ تم إرسال جميع البانلات بنجاح.")

# ==========================================
# 4. إدارة الأزرار والنوافذ المنبثقة (Modals)
# ==========================================
class AcceptModal(discord.ui.Modal, title='تحديد موعد المقابلة'):
    interview_date = discord.ui.TextInput(label='متى موعد المقابلة الصوتية؟', style=discord.TextStyle.short, required=True)

    def __init__(self, user_id: int):
        super().__init__()
        self.user_id = user_id

    async def on_submit(self, interaction: discord.Interaction):
        member = interaction.guild.get_member(self.user_id)
        role = interaction.guild.get_role(CONFIG["acceptedRole"])
        if member and role: await member.add_roles(role)

        accept_embed = discord.Embed(
            title="✨ نتائج التقديم - كلان VANTA ✨",
            description=f"**يا هلا ومرحباً بك يا \"القوت\" في عائلة VANTA!**\n\nنبشرك بأنه تم قبولك مبدئياً وتم إعطاؤك الرتبة الخاصة بالقبول، مبروك عليك هذي الخطوة.\n\n**المرحلة القادمة:** المقابلة الصوتية.\n🗓️ **الموعد:** {self.interview_date.value}\n📍 **مكان المقابلة:** <#{CONFIG['interviewVoice']}>",
            color=discord.Color.green()
        )
        accept_embed.set_thumbnail(url=CONFIG["images"]["logo"])
        accept_embed.set_image(url=CONFIG["images"]["success"])

        # إرسال رسالة القبول بالتكت الأصلية للعضو تلقائياً
        ticket_channel = discord.utils.find(lambda c: member.name.lower() in c.name and "🤝" in c.name, interaction.guild.channels)
        if ticket_channel:
            await ticket_channel.send(content=f"👥 <@{self.user_id}>", embed=accept_embed)

        await interaction.response.send_message("✅ تم إرسال القبول وإعطاء الرتبة بنجاح.", ephemeral=True)

@bot.event
async def on_interaction(interaction: discord.Interaction):
    if interaction.type == discord.InteractionType.component:
        custom_id = interaction.data.get('custom_id', '')

        # أزرار القوانين والعودة
        if custom_id == 'show_rules':
            rules_embed = discord.Embed(title="📜 القوانين الكاملة لسيرفر VANTA Esports", description="1. الاحترام واجب بين جميع الأعضاء والإدارة بدون استثناء.\n2. يمنع السب، العنصرية، الطائفية أو أي كلام مسيء.\n3. يمنع الاستفزاز المتعمد أو إثارة المشاكل بين الأعضاء.\n4. يمنع نشر الروابط أو الإعلانات بدون إذن من الإدارة.\n5. يمنع السبام سواء بالشات أو الرومات الصوتية.\n6. ممنوع إرسال منشنات جماعية بدون سبب.\n7. استخدام الرومات يكون للغرض المخصص لها فقط.\n8. يمنع تشغيل الأصوات المزعجة أو المقاطع المخلة بالفويس.\n9. يمنع التحدث بأمور سياسية أو دينية تسبب جدالات.\n10. ممنوع طلب الرتب أو الصلاحيات بشكل مزعج ومتكرر.\n11. أي عضو داخل VANTA لازم يحط شعار الكلان بالطرف أو البايو.\n12. أعضاء VANTA ملزمين باستخدام #WEAREVANTA بالعناوين أو البثوث.\n13. يمنع انتحال الشخصيات أو تقليد أسماء الإدارة.\n14. يمنع مشاركة معلومات شخصية لك أو لغيرك.\n15. ممنوع التسريب بجميع أنواعه سواء صور أو محادثات.\n16. يمنع استخدام برامج الغش أو التهكير داخل الألعاب.\n17. احترام قرارات الإدارة واجب، وإذا عندك اعتراض افتح تذكرة.\n18. يمنع فتح التذاكر للعب أو المزح.\n19. يمنع إرسال المحتوى المخالف أو المقاطع غير اللائقة.\n20. ممنوع إثارة الفتن بين الكلانات أو المجتمعات الثانية.\n21. الحفاظ على سمعة VANTA مسؤولية كل عضو.\n22. يمنع الدخول للفويس فقط للإزعاج أو التخريب.\n23. أي عضو غير نشط لفترة طويلة قد يتم سحب رتبته أو استبعاده.\n24. يمنع استخدام أسماء أو صور غير محترمة.\n25. يمنع التحريض ضد الإدارة أو الأعضاء.\n26. يمنع نشر حسابات البيع أو التجارة بدون تصريح.\n27. أي استغلال لثغرات السيرفر يعرضك للباند مباشرة.\n28. ممنوع التقليل من أي عضو بسبب مستواه أو عدد متابعينه.\n29. التعاون والتفاعل بين أعضاء الكلان شيء أساسي.\n30. الإدارة لها كامل الحق باتخاذ العقوبة المناسبة لأي مخالفة.", color=CONFIG["color"])
            rules_embed.set_thumbnail(url=CONFIG["images"]["logo"])
            view = discord.ui.View(timeout=None)
            view.add_item(discord.ui.Button(label="Public Chat Rules", style=discord.ButtonStyle.secondary, custom_id="public_chat_rules"))
            view.add_item(discord.ui.Button(label="📌 القوانين السابقة تشمل قوانين السيرفر ايضا", style=discord.ButtonStyle.secondary, disabled=True, custom_id="dummy_2"))
            await interaction.response.send_message(embed=rules_embed, view=view, ephemeral=True)

        elif custom_id == 'public_chat_rules':
            pub_embed = discord.Embed(title="قوانين الشات العام", description="الحد المسموح للإيموجيات 15 فقط\nالحد المسموح للمنشن 10 فقط\nالحد المسموح بالحرف 350 وبعدها يحذفها البوت\nالحد المسموح للصور في الرسالة على حسب الحد الطبيعي للديسكورد حاليا هو 10\nمواضيع الحب ممنوعة بأي شكل من الأشكال\nيمنع منشن الإدارة العليا\nيمنع التحدث بغير اللغة العربية والإنجليزية وعدم التكلم بلغة غير مفهومة يشمل الرسائل والفيديوهات والصور ..ألخ\nيمنع فتح المواضيع المشكوك فيها سواء (دينيه ، عرقيه إلخ)\nيمنع تشويه منظر الشات باي شكل من الأشكال\nيمنع قول (أهينك) أو مشابه لها\nممنوع انتحال شغل الإدارة يعني ممنوع تقول لشخص مثلا المنشن حده يوجد إدارة تنفذ الشغل", color=CONFIG["color"])
            view = discord.ui.View(timeout=None)
            view.add_item(discord.ui.Button(label="Back 🔙", style=discord.ButtonStyle.secondary, custom_id="show_rules"))
            view.add_item(discord.ui.Button(label="📌 القوانين السابقة تشمل قوانين السيرفر ايضا", style=discord.ButtonStyle.secondary, disabled=True, custom_id="dummy_3"))
            await interaction.response.edit_message(embed=pub_embed, view=view)

        # التحكم في رتب المنشن (Toggle)
        elif custom_id.startswith('role_'):
            role_key = custom_id.replace('role_', '')
            member = interaction.user
            
            if role_key == 'all':
                for r_id in CONFIG["notifyRoles"].values():
                    role = interaction.guild.get_role(r_id)
                    if role: await member.add_roles(role)
                return await interaction.response.send_message("✅ تم إعطائك جميع رتب الإشعارات.", ephemeral=True)
            
            if role_key == 'none':
                for r_id in CONFIG["notifyRoles"].values():
                    role = interaction.guild.get_role(r_id)
                    if role: await member.remove_roles(role)
                return await interaction.response.send_message("🗑️ تم إزالة جميع رتب الإشعارات.", ephemeral=True)
            
            role_id = CONFIG["notifyRoles"].get(role_key, 0)
            role = interaction.guild.get_role(role_id)
            if role:
                if role in member.roles:
                    await member.remove_roles(role)
                    await interaction.response.send_message("➖ تم سحب رتبة الإشعار.", ephemeral=True)
                else:
                    await member.add_roles(role)
                    await interaction.response.send_message("➕ تم إعطائك رتبة الإشعار.", ephemeral=True)

        # فتح التكت وإدارة التقديم
        elif custom_id == 'apply_ticket':
            bot.ticket_count += 1
            admin_role = interaction.guild.get_role(CONFIG["adminRole"])
            overwrites = {
                interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
                interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True)
            }
            if admin_role: overwrites[admin_role] = discord.PermissionOverwrite(view_channel=True)
                
            channel = await interaction.guild.create_text_channel(name=f"🟢-{interaction.user.name}-{str(bot.ticket_count).zfill(4)}", overwrites=overwrites)
            success_embed = discord.Embed(description=f"تم إنشاء التكت بنجاح: {channel.mention}", color=discord.Color.green())
            success_embed.set_image(url=CONFIG["images"]["success"])
            await interaction.response.send_message(embed=success_embed, ephemeral=True)
            
            wait_embed = discord.Embed(title="مرحبا تراحيب المطر و السيل", description="ياهلا بك حياك الله\nالحين يجي احد و ياخذ التكت عطنا دقائق يا القوت", color=CONFIG["color"])
            wait_embed.set_image(url=CONFIG["images"]["wait"])
            ticket_view = discord.ui.View(timeout=None)
            ticket_view.add_item(discord.ui.Button(label="Claim", style=discord.ButtonStyle.secondary, custom_id="claim_ticket"))
            ticket_view.add_item(discord.ui.Button(label="Close", style=discord.ButtonStyle.danger, custom_id="close_ticket"))
            await channel.send(embed=wait_embed, view=ticket_view)
            
            log_chan = interaction.guild.get_channel(CONFIG["logChannel"])
            if log_chan: await log_chan.send(f"<@&{CONFIG['adminRole']}> العضو <@{interaction.user.id}> فتح تكت تقديم في {channel.mention}")

        elif custom_id == 'claim_ticket':
            claim_embed = discord.Embed(description=f"تم استلام التكت من قبل الإداري <@{interaction.user.id}>\n\n**اكتب أمر `/start ask` لبدء المقابلة الآلية.**", color=discord.Color.green())
            claim_embed.set_image(url=CONFIG["images"]["success"])
            await interaction.response.edit_message(embed=claim_embed, view=None)
            await interaction.channel.edit(name=f"🤝-{interaction.channel.name.split('-')[1]}")

        elif custom_id == 'close_ticket':
            await interaction.response.send_message("سيتم إغلاق التكت خلال 5 ثوانٍ...")
            await asyncio.sleep(5)
            await interaction.channel.delete()

        # زر القبول وفتح المودل لإنشاء الموعد
        elif custom_id.startswith('accept_'):
            user_id = int(custom_id.split('_')[1])
            await interaction.response.send_modal(AcceptModal(user_id=user_id))

bot.run(CONFIG["token"])