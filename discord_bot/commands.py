from databases.database_handler import DatabaseConnection
from modals.table_maker import table_maker_main
from modals.table_modal import table_command
from utils.followup import followup
from utils.bot_setup import bot
import chatbot.markov as markov
import utils.tools as t
import utils.tools_discord as td
import classes.meta as cm
import classes.followup_support as cfs
import roller
import asyncio
import discord
import discord.ext
import random
import random_game.fireball_sweeper as fireball_sweeper
from datetime import timedelta, datetime
import random_game.animal_apis as cat
import databases.constants as constants


@bot.command(name = 'test')
async def test(ctx: discord.ext.commands.Context):
	if cm.Person(ctx).permission_level < 4:
		t.ic(cm.Person(ctx))
		return

	# that's my id
	await td.send_message(cm.Person(282869456664002581), '', silent = False)


@bot.command(name = 'ping')
async def ping(ctx: discord.ext.commands.Context):
	response_list = {
		"pong": 48,
		"ping": 1,
		"Yes, yes. I'm here, just let me brew another coffee...": 1
	}
	result = t.choice(response_list)
	if result == "ping":
		await td.send_message(ctx, text = result, reply = True)
		await asyncio.sleep(2)
		await td.send_message(ctx, text = "oh, wait no\npong!", reply = True)
	else:
		await td.send_message(ctx, text = result, reply = True)


@bot.command(name = 'pong')
async def pong(ctx: discord.ext.commands.Context):
	response_list = {
		'ping': 49,
		'You wrote "pong" instead of "ping" and now you feel special don\'t you?': 1
	}
	result = t.choice(response_list)
	await td.send_message(ctx, text = result, reply = True)


@bot.command(name = 'emoji')
async def emoji_command(ctx: discord.ext.commands.Context):
	t.ic(ctx.message.clean_content)


@bot.command(name = 'pop')
async def pop_command(ctx: discord.ext.commands.Context):
	cm.Person(ctx)
	await td.send_message(ctx, "||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop|| ||pop||")


# noinspection SpellCheckingInspection
@bot.command(name = 'roll', aliases = ['r', 'e', 'rollthosegoddamndicealready', 'rtgdda'])
async def roll_command(ctx: discord.ext.commands.Context, *, text: str):
	multiplier = False
	num = ''
	for char in text:
		if char.isnumeric():
			num = f'{num}{char}'
		elif char.lower() == 'x':
			multiplier = char
			break
		else:
			break
	
	if multiplier:
		text = text.replace(f'{num}{multiplier}', '')
		multiplier = int(num)
	else:
		multiplier = 1

	await roller.roll_preparser(ctx, text, multiplier)


@bot.tree.command(name = 'roll-multi', description = 'Roll the same dice multiple times.')
@discord.app_commands.describe(multiplier = 'how many times?')
@discord.app_commands.describe(roll = 'roll expression')
async def multi_roll(interaction: discord.Interaction, multiplier: int, roll: str):
	await roller.roll_preparser(interaction, roll, multiplier)


@bot.command(name = 'coinflip', aliases = ['coin', 'c'])
async def coin_old(ctx: discord.ext.commands.Context):
	response_list = {
		f"{cm.Person(ctx).user.display_name} flipped a coin and it landed on... it's side?": 1,
		f"{cm.Person(ctx).user.display_name} flipped a coin and it landed on **heads**!": 49,
		f"{cm.Person(ctx).user.display_name} flipped a coin and it landed on **tails**!": 51
	}
	await td.send_message(ctx, text = t.choice(response_list))


@bot.tree.command(name = 'coinflip', description = 'Flip a coin! (such complexity, but hey if you read it here is a tip: -coin has 1% more tails)')
async def coin_slash(interaction: discord.Interaction):
	response_list = {
		f"{cm.Person(interaction).user.display_name} flipped a coin and it landed on... it's side?": 1,
		f"{cm.Person(interaction).user.display_name} flipped a coin and it landed on **heads**!": 51,
		f"{cm.Person(interaction).user.display_name} flipped a coin and it landed on **tails**!": 49
	}
	await td.send_message(interaction, text = t.choice(response_list))


@bot.tree.command(name = 'const', description = 'Set your Things!')
@discord.app_commands.describe(color = "Set your color! (use #000000 or 0x000000 hex code)")
@discord.app_commands.choices(chat_ignore=[
	discord.app_commands.Choice(name = "on", value = 1),
	discord.app_commands.Choice(name = "off", value = 0)])
async def settings(interaction: discord.Interaction, color: str = '', chat_ignore: int = None):
	person = cm.Person(interaction)

	if color:
		person.settings.color = color

	if chat_ignore is not None:
		person.settings.chat_ignore = chat_ignore

	person.update()
	await td.send_message(interaction, 'Settings updated.')


@bot.tree.command(name = 'titles', description = 'Check someone\'s titles!')
@discord.app_commands.describe(person = '@ the person (optional, defaults to yourself)')
async def titles_request(interaction: discord.Interaction, person: discord.User = None):
	author = cm.Person(interaction)
	if person is None:
		person = author
		ephemeral = True
	else:
		person = cm.Person(person)
		ephemeral = False

	raw = person.get_titles()

	embed = discord.Embed(
		title = f'Titles of {person.user.display_name}',
		description = None,
		color = person.settings.color
	)

	major_titles = []
	minor_titles = []
	for line in raw:
		if line[1] == 'major':
			major_titles.append(line[0])
		else:
			minor_titles.append(line[0])

	if major_titles:
		embed.add_field(name = 'Major Titles:', value = '\n'.join(major_titles), inline = False)
	if minor_titles:
		embed.add_field(name = 'Minor Titles:', value = '\n'.join(minor_titles), inline = False)

	await td.send_message(interaction, '', embed = embed, ephemeral = ephemeral)


@bot.tree.command(name = 'award-title', description = 'Open a vote for someone to gain a title.')
@discord.app_commands.describe(title = 'Write the title here!')
@discord.app_commands.describe(target = '@ the person')
@discord.app_commands.describe(is_major = 'Yes for Major, No for Minor title')
@discord.app_commands.describe(avoid_vote = 'Admin Only')
async def award_title(interaction: discord.Interaction, title: str, target: discord.User, is_major: bool, avoid_vote: bool = False):
	person = cm.Person(interaction)
	target = cm.Person(target, is_banned_allowed = True)
	if target.permission_level < 0:
		await td.send_message(interaction, f"Can't apply title to {target.user.display_name} as they are banned from bot interactions.", ephemeral = True)
		return

	if is_major:
		tier = 'major'
	else:
		tier = 'minor'

	if person.permission_level > 2 and avoid_vote:
		_force_title(title, target, tier)
		await td.send_message(interaction, f"Applied.", ephemeral = True)
		return

	await followup(
		interaction,
		'poll',
		f'{person.user.mention} has called a vote to add the ``{title}`` {tier} title to {target.user.mention}.',
		question = 'Are you in support?',
		options = {
			'Yes': cfs.FollowupAction('function', _force_title, [title, target, tier]),
			'No': cfs.FollowupAction('built-in', 'disable-self'),
			f'Veto (only for admins and {target.user.display_name})': cfs.FollowupAction('built-in', 'disable-self', note = 'veto'),
		},
		veto_power = [target]
	)


def _force_title(title: str, target: cm.Person, tier: str):
	with DatabaseConnection('data') as con:
		cursor = con.cursor()
		cursor.execute(
			'INSERT INTO titles('
			'title,'
			'person_id,'
			'tier) VALUES (?, ?, ?)',
			(
				title,
				target.db_id,
				tier
			)
		)

@bot.tree.command(name = 'remove-title', description = 'Remove a title of yours.')
@discord.app_commands.describe(title = 'The title to remove.')
@discord.app_commands.describe(target = 'Admin only! The person to remove from. (default self)')
async def remove_title(interaction: discord.Interaction, title: str, target: discord.User = None):
	if target is None:
		_remove_title(title, cm.Person(interaction))
		await td.send_message(interaction, 'Title removed.', ephemeral = True)
		return

	if cm.Person(interaction).permission_level < 3:
		await td.send_message(interaction, 'Only admins can remove other\'s titles.')
		return

	_remove_title(title, cm.Person(target))
	await td.send_message(interaction, 'Title removed.', ephemeral = True)


def _remove_title(title: str, person: cm.Person):
	with DatabaseConnection('data') as con:
		cursor = con.cursor()
		cursor.execute(
			'DELETE FROM titles WHERE title = ? AND person_id = ?',
			(title, person.db_id)
		)


@bot.tree.command(name = 'add_personal_response', description = 'Admin only! Add a personal response to poking the bot.')
@discord.app_commands.describe(response = 'Write the response here.')
@discord.app_commands.describe(target = '@ the person')
async def add_personal_response(interaction: discord.Interaction, response: str, target: discord.User):
	if cm.Person(interaction).permission_level < 4:
		await td.send_message(interaction, 'Creator only command.')
		return

	if cm.Person(target).add_response(response):
		await td.send_message(interaction, 'Success')
	else:
		await td.send_message(interaction, 'Failure')


@bot.tree.command(name = 'doom_to_eternal_silence', description = 'Admin only! Silences DiceGod chatbot in the area.')
@discord.app_commands.choices(silence_tier = [
	discord.app_commands.Choice(name = 'Channel', value = 'channel'),
	discord.app_commands.Choice(name = 'Category', value = 'category'),
	discord.app_commands.Choice(name = 'Guild', value = 'guild'),
])
async def silence_dicegod(interaction: discord.Interaction, silence_tier: str):
	if cm.Person(interaction).permission_level < 3:
		await td.send_message(interaction, 'Admin only command.')
		return

	if silence_tier == 'channel':
		area_id = interaction.channel.id
	elif silence_tier == 'category':
		area_id = interaction.channel.category.id
	elif silence_tier == 'guild':
		area_id = interaction.guild.id
	else:
		raise ValueError('Invalid silence_tier.')

	with DatabaseConnection('data') as con:
		cursor = con.cursor()
		cursor.execute(
			'INSERT INTO silent_areas('
			'id, guild, type) VALUES (?, ?, ?)',
			(
				area_id,
				interaction.guild.id,
				silence_tier
			)
		)
	
	await td.send_message(interaction, '> An uneasy silence befalls the land.')


@bot.tree.command(name = 'reinvite_the_almighty', description = 'Admin only! Removes the silence from DiceGod chatbot in the area.')
@discord.app_commands.choices(silence_tier = [
	discord.app_commands.Choice(name = 'Channel', value = 'channel'),
	discord.app_commands.Choice(name = 'Category', value = 'category'),
	discord.app_commands.Choice(name = 'Guild', value = 'guild'),
])
async def reinvite_the_almighty(interaction: discord.Interaction, silence_tier: str):
	if cm.Person(interaction).permission_level < 3:
		await td.send_message(interaction, 'Admin only command.')
		return

	if silence_tier == 'channel':
		area_id = interaction.channel.id
	elif silence_tier == 'category':
		area_id = interaction.channel.category.id
	elif silence_tier == 'guild':
		area_id = interaction.guild.id
	else:
		raise ValueError('Invalid silence_tier.')

	with DatabaseConnection('data') as con:
		cursor = con.cursor()
		cursor.execute(
			'SELECT * FROM silent_areas WHERE id = ? AND guild = ? AND type = ?',
			(
				area_id,
				interaction.guild.id,
				silence_tier
			)
		)
		raw = cursor.fetchall()
		cursor.execute(
			'DELETE FROM silent_areas WHERE id = ? AND guild = ? AND type = ?',
			(
				area_id,
				interaction.guild.id,
				silence_tier
			)
		)

	if len(raw) > 0:
		await td.send_message(interaction, '...and, as it was foretold,\nI am awakened at the sound of a single message.\nYou find yourself... face to face, with the great DiceGod.\nAnd... I suspect you wish me,\nto talk in your future...\nVery well, I shall bless you with my presence in these lands.')


@bot.command(name = "kill")
async def kill_command(ctx: discord.ext.commands.Context, *, other = None):
	t.ic(f'{ctx.author} said "{other}", how rude...')
	# noinspection SpellCheckingInspection
	await ctx.message.add_reaction("<:angycat:817122720227524628>")
	if cm.Person(ctx).permission_level > 2 and ctx.message.mentions:
		result = f"-die {ctx.message.mentions[0].mention}"
	else:
		# noinspection SpellCheckingInspection
		response_list = {
			"Don't be so rude...": 1,
			"ruuuuude": 1,
			"You accidentally mispelled the \"-die\" command.": 2,
			f"-die {ctx.author.mention}": 1,
			f"Quit it {ctx.author.mention}!": 1,
		}
		result = t.choice(response_list)
	if result[0] == "-":
		sent = await td.send_message(ctx, text = result, reply = True, mentions_allowed = True)
		contacting = await sent.reply("Contacting Pinkertons, please do not leave your current area. (○)")
		for i in range(10):
			if i % 2 == 0:
				await contacting.edit(content = "Contacting Pinkertons, please do not leave your current area. (●)")
			else:
				await contacting.edit(content = "Contacting Pinkertons, please do not leave your current area. (○)")
			await asyncio.sleep(1)
		await sent.reply("Pinkertons connection established: Publishing address.")
		await asyncio.sleep(5)
		await sent.reply("Pinkertons connection established: Requesting agent.")
		await asyncio.sleep(6)
		await sent.reply("Pinkertons connection established: Agent granted.\nStandby for annihilation.")
	else:
		await td.send_message(ctx, text = result, reply = True, mentions_allowed = True)


@bot.tree.command(name = 'statistics', description = 'Display your or others roll statistics.')
@discord.app_commands.describe(person = '@ the person you want to get statistics about.')
@discord.app_commands.choices(get_all_rolls = [
	discord.app_commands.Choice(name = 'Yes', value = 1),
	discord.app_commands.Choice(name = 'No', value = 0),
])
async def statistics(interaction: discord.Interaction, person: discord.Member = None, get_all_rolls: int = 0):
	initiator = cm.Person(interaction)
	
	if person:
		target = cm.Person(person)
		ephemeral = False
	else:
		target = initiator
		ephemeral = True

	if get_all_rolls:
		ephemeral = False

	await interaction.response.defer(ephemeral = ephemeral)

	if get_all_rolls:
		with DatabaseConnection("data.db") as connection:
			cursor = connection.cursor()
			cursor.execute("SELECT * FROM statistics")
			rolls = cursor.fetchall()
	else:
		rolls = target.get_rolls()

	rolls_used = []
	rolls_dict = {}
	fields = []

	for roll in rolls:
		if int(roll[4]):
			rolls_used.append(roll)
		try:
			rolls_dict[roll[3]].append(roll[2])
		except KeyError:
			rolls_dict[roll[3]] = [roll[2]]

	key_order = [20, 100, 12, 10, 8, 6, 4, 2]
	new_order = {}
	for k in key_order:
		if k in rolls_dict:
			new_order[k] = rolls_dict[k]
	for k in rolls_dict:
		if k not in new_order:
			new_order[k] = rolls_dict[k]
	rolls_dict = new_order

	key_num = 0
	for key in rolls_dict:
		key_num = key_num + 1
		if key_num > 20:
			break
		minimum = 0
		maximum = 0
		frequent_num = 0
		frequent = t.most_frequent(rolls_dict[key])
		for roll in rolls_dict[key]:
			if roll == 1:
				minimum += 1
			elif roll == key:
				maximum += 1
			if roll == frequent:
				frequent_num += 1

		average = round(sum(rolls_dict[key]) / len(rolls_dict[key]), 2)
		txt = f"""Rolled: {len(rolls_dict[key])}
			Average: {average}
			Most frequent roll: {frequent}
			Rolled {frequent_num} times ({round(frequent_num / len(rolls_dict[key]) * 100, 2)}%)
			Minimum rolls: {minimum} ({round(minimum / len(rolls_dict[key]) * 100, 2)}%)
			Maximum rolls: {maximum} ({round(maximum / len(rolls_dict[key]) * 100, 2)}%)"""
		
		fields.append([f"d{key} stats", txt])

	general = f"Rolled: {len(rolls)}"
	general = general + f"\nFrom which {len(rolls_used)} ({round(len(rolls_used) / len(rolls) * 100, 2)}%) were actually used."

	embed = discord.Embed(
		title = "General Statistics",
		description = general,
		color = initiator.settings.color,
	)
	try:
		embed.set_author(name = initiator.member.display_name, icon_url = initiator.member.avatar.url)
	except AttributeError:
		pass

	for element in fields:
		embed.add_field(name = element[0], value = element[1])
	embed.add_field(name = "Color", value = target.settings.color, inline = False)
	await td.send_message(interaction, embed = embed)


@bot.tree.command(name = "create_table", description = "Trusted only command! Create your own table! (send it in empty)")
async def create_table(interaction: discord.Interaction):
	cm.Person(interaction)
	await table_maker_main(interaction)


@bot.tree.command(name = "table", description = "Manage your own tables! (send it in empty)")
async def table_slash(interaction: discord.Interaction):
	await table_command(interaction)


@bot.command(name = 'copy_db')
async def copy_db(interaction: discord.Interaction):
	if cm.Person(interaction).permission_level < 3:
		await td.send_message(interaction, 'Admin only command.')
		return

	with DatabaseConnection('old_data.db') as connection:
		cursor = connection.cursor()
		cursor.execute("SELECT * FROM statistics")
		rolls = cursor.fetchall()
	
	with DatabaseConnection('data.db') as connection:
		cursor = connection.cursor()
		for roll in rolls:
			roll = roll[:6] + roll[7:]
			if roll[5]:
				cursor.execute(
					'INSERT INTO statistics VALUES (?,?,?,?,?,?,?)',
					roll
				)


@bot.tree.command(name = 'permission_setter', description = 'Admin only: set user permission level.')
@discord.app_commands.choices(action = [
	discord.app_commands.Choice(name = 'Set', value = 'set'),
	discord.app_commands.Choice(name = 'Upgrade', value = 'upgrade'),
	discord.app_commands.Choice(name = 'Downgrade', value = 'downgrade'),
])
@discord.app_commands.choices(permission_level = [
	discord.app_commands.Choice(name = 'Banned', value = -1),
	discord.app_commands.Choice(name = 'Guest', value = 0),
	discord.app_commands.Choice(name = 'Registered', value = 1),
	discord.app_commands.Choice(name = 'Trusted', value = 2),
	discord.app_commands.Choice(name = 'Admin', value = 3),
])
@discord.app_commands.describe(person = '@ the person you want to apply the permission level to.')
@discord.app_commands.describe(role = '@ the role you want to apply the permission level to.')
@discord.app_commands.describe(notify = 'Should people be notified? (default: no)')
async def permission_setter(interaction: discord.Interaction, action: str, permission_level: int, person: discord.Member = None, role: discord.Role = None, notify: bool = False):
	if cm.Person(interaction).permission_level < 4 and permission_level == 3:
		await td.send_message(interaction, 'Only Creator can set Admins.')
		return
	if cm.Person(interaction).permission_level < 3:
		await td.send_message(interaction, 'Admin only command.')
		return
	if not person and not role:
		await td.send_message(interaction, 'Please specify a person or role.')
		return
	if person and role:
		await td.send_message(interaction, 'Please specify either a person or role.')
		return
	
	if person:
		people = [person]
	else:
		people = role.members

	for target in people:
		target = cm.Person(target, is_banned_allowed = True)
		with DatabaseConnection('data.db') as connection:
			cursor = connection.cursor()
			if target.permission_level == 4:
				continue
			if action == 'upgrade':
				cursor.execute('SELECT permission_level FROM people WHERE id = ?;', (target.db_id,))
				target_permission_level = cursor.fetchone()[0]
				if target_permission_level >= permission_level:
					continue
			
			if action == 'downgrade':
				cursor.execute('SELECT permission_level FROM people WHERE id = ?;', (target.db_id,))
				target_permission_level = cursor.fetchone()[0]
				if target_permission_level <= permission_level:
					continue
			
			if target.permission_level > 2 and cm.Person(interaction).permission_level != 4:
				await td.send_message(interaction, 'Can\'t target Admins and above.')
				continue
			
			cursor.execute(
				'UPDATE people SET permission_level = ? WHERE id = ?;',
				(permission_level, target.db_id)
			)
			target = cm.Person(target.db_id, is_banned_allowed = True)
			if notify:
				await td.send_message(target, f'Your standing with DiceGod has changed to ``{str(target.permission_level)}``.')
	
	await td.send_message(interaction, 'Complete.', ephemeral = True)


@bot.tree.command(name = "reload_markov_from_disk", description = "Admin Only")
async def reload_markov_from_disk(interaction: discord.Interaction):
	if cm.Person(interaction).permission_level < 3:
		await td.send_message(interaction, 'Admin only command.')
		return
	
	await markov.load_from_disk()
	await td.send_message(interaction, 'Complete.', ephemeral = True)


@bot.tree.command(name = "get_disappointed_in_your_life", description = "Manually recalculate veterancy roles.")
@discord.app_commands.describe(person = '@ the person you want to disappoint.')
async def veterancy_recalc(interaction: discord.Interaction, person: discord.Member = None):
	disappointment = await td.veterancy_calc(bot.get_channel(911770517533507604), person)
	await td.send_message(interaction, disappointment, ephemeral = False)


@bot.command(name = "veterancy", description = "Manually recalculate veterancy roles.")
async def veterancy_recalc_old(ctx: discord.ext.commands.Context):
	if ctx.message.mentions:
		disappointment = await td.veterancy_calc(bot.get_channel(911770517533507604), ctx.message.mentions[0])
	else:
		disappointment = await td.veterancy_calc(bot.get_channel(911770517533507604), ctx.author)
	
	await td.send_message(ctx, disappointment)


@bot.command(name = "sync")
async def sync(ctx: discord.ext.commands.Context):
	if cm.Person(ctx).permission_level < 4:
		await td.send_message(ctx, 'Creator only command.')
		return

	synced = await bot.tree.sync()
	await td.send_message(ctx, f"Synced {len(synced)} command(s)")


@bot.tree.command(name = "quote_game", description = "Guess on who's quote it is.")
@discord.app_commands.choices(round_length = [
	discord.app_commands.Choice(name = '30sec (recommended)', value = 30),
	discord.app_commands.Choice(name = '1 minute', value = 60),
	discord.app_commands.Choice(name = '5 minutes', value = 60*5),
	discord.app_commands.Choice(name = '1 hour (if you just want to leave it open)', value = 60*60),
])
async def quote_game(interaction: discord.Interaction, round_length: int = 30):
	round_length = int(round_length)
	messages = [message async for message in bot.get_channel(1028765263438557325).history(limit=None)]
	quotes = []
	mentions = []
	
	for message in messages:
		content = message.content
		if "```" not in content:
			continue
		
		end = -1
		while True:
			try:
				start = content.index("```", end + 1)
				end = content.index("```", start + 1)
				quote = content[start + 3:end]
				mention = content[content.index("@", end)+1:content.index(">", end)]
				if mention.isnumeric():
					quotes.append([quote, mention])
					mentions.append(mention)
			except ValueError:
				break
		
	quote_to_use = random.choice(quotes)
	quote_to_use[0] = quote_to_use[0].strip()
	while True:
		versus = random.choice(mentions)
		if quote_to_use[1] != versus:
			break

	if round_length == 30:
		time = "30 seconds"
	elif round_length == 60:
		time = "1 minute"
	elif round_length == 60*5:
		time = "5 minutes"
	else:
		time = "1 hour"
	
	guild = bot.get_guild(562373378967732226)
	person1 = guild.get_member(int(quote_to_use[1]))
	if person1 is None:
		person1 = bot.get_user(int(quote_to_use[1]))
	person2 = guild.get_member(int(versus))
	if person2 is None:
		person2 = bot.get_user(int(versus))

	people = [
		[quote_to_use[1], person1.display_name],
		[versus, person2.display_name],
	]
	random.shuffle(people)

	poll = discord.Poll(
		duration = timedelta(hours = 24),
		question = f'Quote: "{quote_to_use[0]}"',
	)
	poll.add_answer(text = people[0][1])
	poll.add_answer(text = people[1][1])

	sent: discord.InteractionCallbackResponse = await td.send_message(interaction, f'Who said the following vote?\n-# voting time: {time}', poll = poll)
	sent: discord.Message = sent.resource
	await asyncio.sleep(round_length)
	
	answers = sent.poll.answers
	correct = []
	incorrect = []
	for answer in answers:
		if answer.text == people[0][1]:
			answer_id = people[0][0]
		else:
			answer_id = people[1][0]
		
		if answer_id == quote_to_use[1]:
			correct = correct + [voter async for voter in answer.voters()]
		else:
			incorrect = incorrect + [voter async for voter in answer.voters()]

	await td.send_message(sent, f'**Quote Game Results**\nThe quote was:\n```{quote_to_use[0]}```\nQuote from, and votes:\n:white_check_mark: {person1.display_name}: {", ".join([member.mention for member in correct])}\n:octagonal_sign: {person2.display_name}: {", ".join([member.mention for member in incorrect])}')
	await sent.delete()


@bot.command(name = "scared_satan")
async def scared_satan(ctx: discord.ext.commands.Context):
	if cm.Person(ctx).permission_level < 4:
		await td.send_message(ctx, 'Only the Creator can summon satan.')
		return

	identify_santa = {
		520697326679883808: ['Anna',   []],
		152824369805131776: ['Bence',  [463641084971712514]],
		886672003396927530: ['Dani',   [1426619260893003937]],
		282869456664002581: ['Endre',  []],
		377469395007438849: ['Márk',   [618475228695232532]],
		875753704685436938: ['Nika',   []],
		618475228695232532: ['Regő',   [377469395007438849]],
		463641084971712514: ['Ági',    [152824369805131776]],
		#242727379447971840: ['Andris', []],
		1426619260893003937:['Csenge', [886672003396927530]],
		332925665424834560: ['Eszter', []],
		#951125025942016031: ['TactiTester', []],
	}

	secret_santa_keys = list(identify_santa.keys())

	while True:
		partner_match = False
		random.shuffle(secret_santa_keys)

		for i in range(len(secret_santa_keys) - 1):
			_, partners = identify_santa[secret_santa_keys[i]]
			pass
			for partner in partners:
				pass
				if partner == secret_santa_keys[i + 1]:
					partner_match = True
					break

		for partner in identify_santa[secret_santa_keys[-1]][1]:
			pass
			if partner == secret_santa_keys[0]:
				partner_match = True
				break

		if not partner_match: break

	for i in range(len(secret_santa_keys)):
		try:
			txt = f"You are gifting to {identify_santa[secret_santa_keys[i + 1]][0]}"
		except IndexError:
			txt = f"You are gifting to {identify_santa[secret_santa_keys[0]][0]}"

		await td.send_message(cm.Person(identifier = secret_santa_keys[i]), txt, silent = False)


@bot.tree.command(name = "fireball_sweeper", description = "Oh no! The wizards are casting a bunch of fireballs from the coast!")
@discord.app_commands.choices(size = [
	discord.app_commands.Choice(name = 'small', value = 8),
	discord.app_commands.Choice(name = 'medium', value = 15),
	discord.app_commands.Choice(name = 'large', value = 24),
])
@discord.app_commands.choices(difficulty = [
	discord.app_commands.Choice(name = 'easy', value = 0.1),
	discord.app_commands.Choice(name = 'medium', value = 0.2),
	discord.app_commands.Choice(name = 'hard', value = 0.3),
])
async def fireball(interaction: discord.Interaction, size: int, difficulty: float):
	await fireball_sweeper.start(interaction, int(size), float(difficulty))


@bot.tree.command(name = "cat_of_the_day", description = "Get your personal cat of the day!")
async def cat_of_the_day(interaction: discord.Interaction):
	person = cm.Person(interaction)
	last_use = constants.CATS_O_DAY.get(person.db_id, datetime(2000, 1, 1))
	now = datetime.now()
	
	if person.user.id == 520697326679883808:  # Anna's infinity pass
		await td.send_message(interaction, cat.get_cat(), ephemeral = True, silent = False)
	elif last_use.date() != now.date():
		await td.send_message(interaction, cat.get_cat(), ephemeral = True, silent = False)
		constants.CATS_O_DAY[person.db_id] = now
	else:
		await td.send_message(interaction, 'HOW DARE YOU REQUEST MORE THAN ONE CAT A DAY?\nDO NOT CROSS ME FOOL.\n-# management will hear about this :eyes:', ephemeral = False, silent = False)
		await td.send_message(cm.Person(282869456664002581), f'Warning: {person.user.display_name} tried to abuse the cat command.', silent = False)


@bot.tree.command(name = "frog_of_the_day", description = "Get your personal frog of the day!")
async def frog_of_the_day(interaction: discord.Interaction):
	person = cm.Person(interaction)
	last_use = constants.FROG_O_DAY.get(person.db_id, datetime(2000, 1, 1))
	now = datetime.now()

	if last_use.date() != now.date():
		await td.send_message(interaction, cat.get_frog(), ephemeral = True, silent = False)
		constants.FROG_O_DAY[person.db_id] = now
	else:
		await td.send_message(interaction, 'HOW DARE YOU REQUEST MORE THAN ONE FROG A DAY?\nDO NOT CROSS ME FOOL.\n-# management will hear about this :eyes:', ephemeral = False, silent = False)
		await td.send_message(cm.Person(282869456664002581), f'Warning: {person.user.display_name} tried to abuse the frog command.', silent = False)

@bot.tree.command(name = 'character_management', description = 'Manage your own characters.')
async def character_management(interaction: discord.Interaction):
	person = cm.Person(interaction)


pass
