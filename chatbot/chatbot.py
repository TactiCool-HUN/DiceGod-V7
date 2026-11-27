from utils.bot_setup import bot
from databases.database_handler import DatabaseConnection
import databases.constants as c
import classes.meta as cm
import chatbot.markov as markov
import utils.tools_discord as td
import utils.tools as t
import random
import discord
import asyncio
import databases.bot_state as bot_state
import random_game.fireball_sweeper as fireball_sweeper
import random_game.animal_apis as cat


def in_silent_area(message: discord.Message) -> bool:
	with DatabaseConnection('data') as con:
		cursor = con.cursor()
		cursor.execute(
			'SELECT * FROM silent_areas'
		)
		raw = cursor.fetchall()
	
	try:
		for line in raw:
			if line[2] == 'channel' and message.guild.id == line[1] and message.channel.id == line[0]:
				return True
			elif line[2] == 'category' and message.guild.id == line[1] and message.channel.category.id == line[0]:
				return True
			elif line[2] == 'guild' and message.guild.id == line[0]:
				return True
	except AttributeError:
		return False

	return False


def text_rando(text: str, **kwargs) -> str:
	case_rando = kwargs.get('case_rando', True)
	ending_rando = kwargs.get('ending_rando', True)

	if case_rando:
		match random.randint(1, 20):
			case 1:
				text = text.upper()
			case 2:
				text = text.capitalize()
			case 3:
				text = text.capitalize()
			case 4:
				text = text.capitalize()
			case _:
				pass

	if ending_rando:
		match random.randint(1, 20):
			case 1:
				text += '.'
			case 2:
				text += '!'
			case 3:
				text += '?'
			case 4:
				text += '?!'
			case _:
				pass

	return text


def stealthifier(thread: bool, content: str, text_to_send: str) -> str:
	if thread:
		text_to_send = '(' + text_to_send + ')'
	if len(content) != 0 and content[0] == '(' and content[-1] == ')':
		text_to_send = '(' + text_to_send + ')'

	return text_to_send


def fool_finder(content: str):
	fools = []
	local_fool = []

	for i, char in enumerate(content):
		match len(local_fool):
			case 0:
				if char == 'f':
					local_fool.append(i)
			case 1:
				if char == 'f':
					local_fool[0] = i
				if char == 'o':
					local_fool.append(i)
			case 2:
				if char == 'o':
					local_fool.append(i)
			case 3:
				if char == 'l':
					local_fool.append(i)
					fools.append(local_fool)
					local_fool = []
	
	if len(fools) > 0:
		if len(fools) == 1 and random.randint(1, 1000) < 999:
			return None
		elif len(fools) == 2 and random.randint(1, 200) < 199:
			return None
		elif len(fools) == 3 and random.randint(1, 100) < 99:
			return None
		elif len(fools) > 3 and random.randint(1, 100) < 97:
			return None
		
		for fool in reversed(fools):
			try:
				content = content[:fool[3]] + content[fool[3]] + '``' + content[fool[3] + 1:]
			except IndexError:
				content = content[:fool[3]] + content[fool[3]] + '``'
			
			if fool[2] + 1 != fool[3]:
				content = content[:fool[2]] + content[fool[2]] + '``' + content[fool[2] + 1:fool[3]] + '``' + content[fool[3]:]
			
			if fool[1] + 1 != fool[2]:
				content = content[:fool[1]] + content[fool[1]] + '``' + content[fool[1] + 1:fool[2]] + '``' + content[fool[2]:]
			
			if fool[0] + 1 != fool[1]:
				content = content[:fool[0]] + '``' + content[fool[0]] + '``' + content[fool[0] + 1:fool[1]] + '``' + content[fool[1]:]
			else:
				content = content[:fool[0]] + '``' + content[fool[0]] + content[fool[1]:]

		content = content.replace('````', '')
		content = content.replace('\n', '\n> ')
		return f'Fool found!\n> {content}\n\n-# Message foolishness level: {len(fools)}.'
	return None


async def response_director(message: discord.Message):
	learn = True
	for game in bot_state.active_fireball_sweeper_games:
		if message.reference and game['id'] == message.reference.message_id:
			await fireball_sweeper.response(message)
			return
		elif game['channel_id'] == message.channel.id and (message.content[:4] in ['flag', 'mark', 'open'] or message.content[:7] == 'explore'):
			await fireball_sweeper.response(message, game['id'])
			learn = False
	
	person = cm.Person(message.author)
	if person.settings.chat_ignore:
		return

	# noinspection PyTypeChecker
	content: str = message.clean_content
	if message.guild is not None and learn:
		asyncio.create_task(markov.markov_learner(content, message.guild.id))

	if in_silent_area(message):
		return
	thread = isinstance(message.channel, discord.Thread)
	chatty_triggered = False

	if bot.user.mentioned_in(message):
		chatty_triggered = True
	elif 'dicegod' in content.replace(' ', '').lower():
		chatty_triggered = True
	elif 'dg' in content.replace(' ', '').lower():
		chatty_triggered = True

	response_list = []

	if chatty_triggered:
		title_spoken = text_rando('{random_title(True)} has spoken', case_rando = False) + '"'
		name_spoken = text_rando('{display_name} has spoken', case_rando = False) + '"'
		responses = {
			text_rando('yes'): 1 + int(person.permission_level),
			text_rando('no'): 5 - int(person.permission_level),
			text_rando('maybe'): 2,
			'f"' + title_spoken: 0.8,
			'f"' + name_spoken: 0.1,
			'f"{markov.markovifier(message.guild.id)}"': 3,
		}
		for line in person.get_responses():
			responses[line[0]] = 1

		response = t.choice(responses)
		if response[:2] == 'f"':
			response = t.eval_safe(response, {
				'random_title': person.get_random_title,
				'display_name': person.user.display_name,
				'markov.markovifier': markov.markovifier,
				'markov': markov,
				'message.guild.id': message.guild.id,
				'message': message,
			})
		response_list.append(stealthifier(thread, content, response))

	if '69' in content:
		response_list.append(stealthifier(thread, content, text_rando('nice')))
	if '*huggies*' in content:
		response_list.append(stealthifier(thread, content, '*huggies*'))
	elif 'huggies' in content:
		response_list.append(stealthifier(thread, content, 'huggies'))
	if 'meme' in content:
		response_list.append(stealthifier(thread, content, text_rando('the DNA of the soul')))
	if 'say what?' in content:
		response_list.append(stealthifier(thread, content, text_rando('what?', ending_rando = False)))
	if ('no u' in content or 'no you' in content) and random.randint(1, 5) != 1:
		response_list.append(stealthifier(thread, content, text_rando('no u')))
	if 'goodbot' in content.lower().replace(' ', ''):
		response_list.append(stealthifier(thread, content, '<:zorablush:1021403403768844308>'))
	if 'clanker' in content.lower():
		response_list.append(stealthifier(thread, content, '<:KyrAAAAH:1058349087965065256>'))
	"""
	temp = fool_finder(content)
	if temp is not None:
		response_list.append(stealthifier(thread, content, temp))
	"""
	if response_list:
		await td.send_message(message, '\n\n'.join(response_list))

	if random.randint(1, 250) == 169:
		await message.add_reaction(t.choice(c.DG_FAVOURITE_EMOJIS))

	if message.guild is None and len(message.attachments) > 0:
		if random.randint(1, 20) == 1:
			time = random.randint(0, 3600)
			await asyncio.sleep(time)
			cat_url = cat.get_cat()
			await td.send_message(message, cat_url, reply = False, silent = False)

pass
