import sqlite3
from icecream import ic


class DatabaseConnection:
	def __init__(self, host):
		self.connection = None
		if host[-3:] == '.db':
			self.host = f'databases/{host}'
		else:
			self.host = f'databases/{host}.db'

	def __enter__(self):
		self.connection = sqlite3.connect(self.host)
		cursor.execute("PRAGMA foreign_keys = ON;")
		return self.connection

	def __exit__(self, exc_type, exc_val, exc_tb):
		self.connection.commit()
		self.connection.close()


# ENSURE TABLES
with DatabaseConnection('data') as connection:
	cursor = connection.cursor()
	# - - - people - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS people('
		'id integer,'
		'name text,'  # discord official username
		'discord_id integer,'
		'permission_level integer default 0,'
		'color text default "0x000000",'
		'chat_ignore integer default 0,'
		'PRIMARY KEY (id),'
		'UNIQUE (discord_id)'
		')'
	)
	# - - - titles - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS titles('
		'title text,'
		'person_id integer not null,'
		'tier text not null,'
		'PRIMARY KEY (title)'
		')'
	)
	# - - - responses - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS responses('
		'id integer,'
		'response text,'
		'PRIMARY KEY (id),'
		'UNIQUE(response)'
		')'
	)
	# - - - con_response_people - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS con_response_person('
		'person_id integer not null,'
		'response_id integer not null,'
		'PRIMARY KEY (person_id, response_id),'
		'FOREIGN KEY (person_id) REFERENCES people(id) ON DELETE CASCADE, '
		'FOREIGN KEY (response_id) REFERENCES responses(id) ON DELETE CASCADE'
		')'
	)
	# - - - silent_area - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS silent_areas('
		'id integer not null,'
		'guild integer not null,'
		'type text not null,'
		'PRIMARY KEY (id)'
		')'
	)
	# - - - statistics - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS statistics('
		'id integer not null,'
		'owner_id integer not null,'  # discord id
		'outcome integer not null,'
		'size integer not null,'
		'used integer not null,'
		'die_text text not null,'
		'date timestamp not null,'
		'PRIMARY KEY (id)'
		')'
	)
	# - - - tables - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS tables('
		'id integer not null,'
		'table_name text not null,'
		'gm_id integer not null,'
		'role_id integer not null,'
		'guest_id integer not null,'
		'PRIMARY KEY (id)'
		')'
	)
	# - - - followup_saves - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS followup_saves('
		'id integer not null,'
		'guild_id integer not null,'
		'channel_id integer not null,'
		'message_id integer not null,'
		'followup_type text not null,'
		'options text,'
		'veto_power text,'
		'expire_date timestamp not null,'
		'PRIMARY KEY (id)'
		')'
	)
	# - - - characters - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS characters('
		'id integer not null,'
		'name text not null,'
		'person_id integer not null,'
		'PRIMARY KEY (id),'
		'UNIQUE (id, person_id),'
		'FOREIGN KEY (person_id) REFERENCES people(id) ON DELETE CASCADE'
		')'
	)
	# - - - voices - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS voices('
		'id integer not null,'
		'PRIMARY KEY (id)'
		')'
	)
	# - - - con_character_voice - - -
	cursor.execute(
		'CREATE TABLE IF NOT EXISTS con_character_voice('
		'person_id integer not null,'
		'character_id integer not null,'
		'voice_id integer not null,'
		'PRIMARY KEY (person_id, voice_id),'
		'FOREIGN KEY (character_id, person_id) REFERENCES characters(id, person_id) ON DELETE CASCADE, '
		'FOREIGN KEY (voice_id) REFERENCES voices(id) ON DELETE CASCADE'
		')'
	)

	# add creator
	try:
		cursor.execute(
			'INSERT OR IGNORE INTO people('
			'name, discord_id, permission_level, color'
			') VALUES (?, ?, ?, ?)',
			(
				'tacticool_',
				282869456664002581,
				4,
				'0x4177b3'
			)
		)
		cursor.execute(
			'INSERT OR IGNORE INTO titles('
			'title, person_id, tier'
			') VALUES (?, (SELECT id FROM people WHERE discord_id = 282869456664002581), ?)',
			(
				'Creator',
				'major'
			)
		)
	except Exception as e:
		ic(f'base data filling error:\n{e}')
	
	# add base silences
	try:
		cursor.execute(
			'INSERT OR IGNORE INTO silent_areas('
			'id, guild, type) VALUES (?, ?, ?)',
			(
				996065301055688794,  # dicegod sanctuary
				562373378967732226,  # rpg corner
				'category'
			)
		)
		cursor.execute(
			'INSERT OR IGNORE INTO silent_areas('
			'id, guild, type) VALUES (?, ?, ?)',
			(
				1032650247622639686,  # void
				562373378967732226,  # rpg corner
				'channel'
			)
		)
	except Exception as e:
		ic(f'base data filling error:\n{e}')

pass
