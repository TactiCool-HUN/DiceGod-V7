import discord.ext
import classes.meta as cm
import classes.dicebot as cd
import utils.tools as t
import utils.followup as uf
import databases.constants as c
from databases.database_handler import DatabaseConnection
import datetime
import discord
import re

from utils.followup import FollowupButton


async def veterancy_calc(hall_of_fame: discord.TextChannel, user: discord.Member = None):
	# TODO: breaks if user is None?
	messages = [message async for message in hall_of_fame.history(limit=None)]
	user_scores = dict()
	user_time = 0
	user_vet_rank = None
	
	for msg in messages:
		point_value = 1
		adventure_duration = 0
		match = re.search(r"Duration \(irl\): (\d+)", msg.content)
		if match:
			adventure_duration = int(match.group(1))
			if adventure_duration > 365:
				point_value = 2
		for mention in msg.mentions:
			user_scores[mention] = user_scores.get(mention, 0) + point_value
			if mention.id == user.id:
				user_time += adventure_duration
	
	for member in user_scores.keys():
		member: discord.Member
		if not isinstance(member, discord.Member):
			continue
		try:
			score = user_scores[member]
			target_role = member.guild.get_role(c.VETERANCY_ROLE_BY_POINT.get(score, c.VETERANCY_ROLE_BY_POINT[max(c.VETERANCY_ROLE_BY_POINT.keys())]))
			if user.id == member.id:
				user_vet_rank = target_role
			target_role_found = False
			for role in member.roles:
				role: discord.Role
				if role.id == target_role.id:
					target_role_found = True
					continue
				if role.id in c.VETERANCY_ROLES:
					await member.remove_roles(role, reason = "Veterancy adjustment.")
		
			if not target_role_found:
				await member.add_roles(target_role, reason = "Veterancy adjustment.")
				await send_message(member, f"You reached a new veterancy role in the RPG Corner: {target_role.name}")
		except Exception as e:
			await send_message(cm.Person(282869456664002581), f"Veterancy calc failed\n\n{e}")
	
	user_time = user_time / 7 * 0.9  # divide so it's weeks, about 90% of weeks have sessions
	user_time = int(user_time * 3)  # each session is about 3 hours long
	disappointment = f"{user.display_name} has spent at least {user_time} hours sitting on sessions.\nThey are at veterancy rank {user_vet_rank.name} with {user_scores[user]} points."
	
	return disappointment


async def send_message(
		identifier: discord.TextChannel | discord.Message | discord.Interaction | discord.ext.commands.Context | discord.Member | cm.Person,
		text: str = '',
		**kwargs
) -> discord.Message | discord.InteractionCallbackResponse:
	"""
	:param identifier: TextChannel | Message | Interaction | Context | Member | Person
	:param text: str
	:key ephemeral: bool
	:key reply: bool
	:key silent: bool
	:key embed: embed
	:key followups: list[FollowupButton]
	:key poll: discord.Poll
	:key mentions_allowed: bool
	:return: discord.Message | discord.InteractionCallbackResponse
	"""
	ephemeral: bool = kwargs.get('ephemeral', False)
	reply: bool = kwargs.get('reply', False)
	silent: bool = kwargs.get('silent', True)
	mention_reply: bool = reply and not silent
	embed: discord.Embed | None = kwargs.get('embed', discord.utils.MISSING)
	poll: discord.Poll | None = kwargs.get('poll', discord.utils.MISSING)
	followups: list[FollowupButton] = kwargs.get('followups', None)
	if followups:
		view: discord.ui.View = uf.get_followup_view(followups)
	else:
		view: discord.ui.View = discord.ui.View()
	if not kwargs.get('mentions_allowed', False):
		text = text.replace('@', '')

	sent: discord.Message | None = None

	match type(identifier):
		case discord.Interaction:
			identifier: discord.Interaction
			try:
				# noinspection PyUnresolvedReferences
				sent: discord.Message = await identifier.response.send_message(
					content = text,
					embed = embed,
					poll = poll,
					silent = silent,
					ephemeral = ephemeral,
					view = view,
				)
			except discord.errors.InteractionResponded:
				sent: discord.Message = await identifier.edit_original_response(
					content = text,
					embed = embed,
					poll = poll,
					view = view,
				)
		case discord.ext.commands.Context | discord.Message | discord.InteractionMessage:
			if isinstance(identifier, discord.Message) or isinstance(identifier, discord.InteractionMessage):
				reply = True
				identifier: discord.Message
			else:
				identifier: discord.ext.commands.Context

			if reply:
				sent: discord.Message = await identifier.reply(
					content = text,
					embed = embed,
					poll = poll,
					silent = silent,
					view = view,
					mention_author = mention_reply,
				)
			else:
				sent: discord.Message = await identifier.send(
					content = text,
					embed = embed,
					poll = poll,
					silent = silent,
					view = view,
				)
		case discord.User | discord.Member | cm.Person:
			if isinstance(identifier, cm.Person):
				user: discord.User = identifier.user
			else:
				user: discord.User | discord.Member = identifier

			channel = await user.create_dm()
			sent: discord.Message = await channel.send(
				content = text,
				embed = embed,
				poll = poll,
				silent = silent,
				view = view,
			)
		case discord.TextChannel:
			identifier: discord.TextChannel
			sent: discord.Message = await identifier.send(
				content = text,
				embed = embed,
				poll = poll,
				silent = silent,
				view = view,
			)
		case _:
			raise TypeError(f"invalid Identifier type in dt.send_message()\nIdentifier type: {type(identifier)}\nIdentifier: {identifier}")

	if sent is None:
		raise ValueError('sent is none?!')
	else:
		if followups:
			view.message = sent
			await sent.edit(view = view)
		return sent


def roll_recursive_builder(roll_pieces: list[cd.RollPiece], unresolved: bool = False) -> str:
	builder = []
	for part in roll_pieces:
		if part.type == 'roll_piece':
			builder.append(roll_recursive_builder(part.value, unresolved))
		elif part.type == 'die':
			if unresolved:
				builder.append(f'{part.value.amount}d{part.value.size}{part.value.modifiers}')
			else:
				builder.append(str(part.value))
		else:
			builder.append(str(part.value))
		if part.damage_type is not None:
			builder.append(c.DAMAGE_TYPES[part.damage_type])
	
	return f"({' '.join(builder)})"


def roll_recursive_fields(roll_pieces: list[cd.RollPiece], person: cm.Person) -> list:
	fields = []
	for part in roll_pieces:
		if part.type == 'roll_piece':
			fields = fields + roll_recursive_fields(part.value, person)
		elif part.type == 'die':
			die: cd.Die = part.value
			value = ''
			first = True
			for i, roll in enumerate(die.rolls):
				if i % 2 == 0:
					if not first:
						value += '\n'
					else:
						first = False
					if roll[1]:
						value += f'Roll #{i + 1}: **{roll[0]}**'
					else:
						value += f'~~Roll #{i + 1}: **{roll[0]}**~~'
				else:
					if roll[1]:
						value += f' | Roll #{i + 1}: **{roll[0]}**'
					else:
						value += f' | ~~Roll #{i + 1}: **{roll[0]}**~~'

				with DatabaseConnection('data') as con:
					cursor = con.cursor()
					cursor.execute(
						'INSERT INTO statistics('
						'owner_id,'
						'outcome,'
						'size,'
						'used,'
						'die_text,'
						'date'
						') VALUES (?, ?, ?, ?, ?, ?)',
						(
							person.user.id,
							roll[0],
							die.size,
							roll[1],
							f'{die.amount}d{die.size}{die.modifiers}',
							datetime.datetime.now()
						)
					)

			fields.append([f'{die.amount}d{die.size}{die.modifiers}', value])
		
	return fields


async def send_roll(
		identifier: discord.Interaction | discord.ext.commands.Context,
		roll_pieces: list[list[cd.RollPiece]]
):
	roll_summary = roll_pieces[1]
	roll_pieces = roll_pieces[0]
	
	builder = []
	for part in roll_summary:
		if part.type == 'operator':
			if part == '-':
				builder.append(':no_entry:')
			else:
				builder.append(f'**{part}**')
		else:
			builder.append(t.num2emoji(int(part.value)))
			if part.damage_type is not None:
				builder.append(c.DAMAGE_TYPES[part.damage_type])
	
	title = f'**Roll Result:** {"".join(builder)}'
	
	description = roll_recursive_builder(roll_pieces)[1:-1].replace('*', '\\*')
	if description[0] == '-':
		description = '\\' + description

	person = cm.Person(identifier)

	embed = discord.Embed(
		title = title,
		description = description,
		color = person.settings.color
	)

	fields = roll_recursive_fields(roll_pieces, person)
	for field in fields:
		embed.add_field(name = field[0], value = field[1])

	embed.set_footer(text = f'{person.get_random_title(include_name = True)}', icon_url = person.user.avatar.url)
	
	from roller import roll_initiation
	followups = [uf.FollowupButton(
		'\U0001F504',
		'',
		uf.cfs.FollowupAction('async-function', roll_initiation, [identifier, '', 1, roll_pieces])
	)]

	await send_message(
		identifier,
		'',
		embed = embed,
		reply = True,
		followups = followups,
	)


async def send_pack(
		identifier: discord.Interaction | discord.ext.commands.Context,
		packed_roll_pack: list[list[list[cd.RollPiece]]],
):
	total = 0
	fields = []
	for i, pack in enumerate(packed_roll_pack):
		builder = []
		for part in pack[1]:
			if part.type == 'operator':
				if part == '-':
					builder.append(':no_entry:')
				else:
					builder.append(f'**{part}**')
			else:
				total += int(part.value)
				builder.append(t.num2emoji(int(part.value)))
				if part.damage_type is not None:
					builder.append(c.DAMAGE_TYPES[part.damage_type])
		
		mega_value = []
		for part in pack[0]:
			if part.type == 'die':
				die = part.value
				value = ''
				first = True
				for j, roll in enumerate(die.rolls):
					if j % 2 == 0:
						if not first:
							value += '\n'
						else:
							first = False
						if roll[1]:
							value += f'Roll #{j + 1}: **{roll[0]}**'
						else:
							value += f'~~Roll #{j + 1}: **{roll[0]}**~~'
					else:
						if roll[1]:
							value += f' | Roll #{j + 1}: **{roll[0]}**'
						else:
							value += f' | ~~Roll #{j + 1}: **{roll[0]}**~~'
				mega_value.append(f'__Rolls [{die.amount}d{die.size}{die.modifiers}]__\n{value}')

		fields.append([f'**Sum #{i + 1} - {"".join(builder)}**', '\n'.join(mega_value)])

	roll_text = roll_recursive_builder(packed_roll_pack[0][0], True)[1:-1].replace('*', '\*')
	if roll_text[0] == '-':
		roll_text = '\\' + roll_text
	description = f'Combined Sum: {total}\nRoll Text: {roll_text}\nTimes: {len(packed_roll_pack)}'
	
	person = cm.Person(identifier)
	embed = discord.Embed(
		title = 'Multi-Roll',
		description = description,
		color = person.settings.color
	)

	for field in fields:
		embed.add_field(name = field[0], value = field[1], inline = False)

	embed.set_footer(text = f'{person.get_random_title(include_name = True)}', icon_url = person.user.avatar.url)

	from roller import roll_initiation
	followups = [uf.FollowupButton(
		'\U0001F504',
		'',
		uf.cfs.FollowupAction('async-function', roll_initiation, [identifier, '', len(packed_roll_pack), packed_roll_pack[0][0]])
	)]

	await send_message(
		identifier,
		'',
		embed = embed,
		reply = True,
		followups = followups,
	)


class Load:
	"""
	Displays loading, sends error message before throwing the exception
	"""
	def __init__(self, interaction: discord.Interaction | discord.ext.commands.Context, text: str):
		self.interaction = interaction
		self.text = text

	async def __aenter__(self):
		if isinstance(self.interaction, discord.Interaction):
			# noinspection PyUnresolvedReferences
			await self.interaction.response.defer()
		else:
			self.message = await send_message(self.interaction, f'``LOADING``\n``{self.text}``')

	async def __aexit__(self, exc_type, exc_val, exc_tb):
		error = f'DiceGod encountered an error during the processing of:\n``{self.text}``.\n```py\n{exc_type}```Error value```py\n{exc_val}```'
		if exc_type is not None:
			if isinstance(self.interaction, discord.Interaction):
				await self.interaction.edit_original_response(content = error)
			else:
				await self.message.edit(content = error)
		else:
			if isinstance(self.interaction, discord.Interaction):
				pass
			else:
				await self.message.delete()


pass
