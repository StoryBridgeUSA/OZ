#!/usr/bin/env python3
"""
Create and populate the StoryBridge SQLite database
Consolidates all lookup data from the processor
"""

import sqlite3
import json
from datetime import datetime

DB_PATH = '/home/claude/storybridge.db'

# Connect and create schema
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Read and execute schema
with open('/home/claude/sbl_database_schema.sql', 'r') as f:
    schema = f.read()
    cursor.executescript(schema)

print("Schema created successfully")

# ============================================
# POPULATE PHRASAL VERBS
# ============================================
phrasal_verbs = {
    'put': ['on', 'off', 'out', 'away', 'down', 'up'],
    'take': ['off', 'out', 'away', 'down', 'up', 'on'],
    'get': ['up', 'out', 'off', 'away', 'back', 'on'],
    'go': ['on', 'out', 'away', 'back'],
    'come': ['on', 'out', 'back', 'in'],
    'turn': ['on', 'off', 'around', 'back'],
    'give': ['up', 'away', 'back', 'out'],
    'look': ['up', 'out', 'after', 'for'],
    'make': ['up', 'out'],
    'set': ['up', 'out', 'off'],
    'run': ['away', 'out', 'off'],
    'fall': ['down', 'off', 'out'],
    'pick': ['up', 'out'],
    'hold': ['on', 'up', 'out'],
    'keep': ['on', 'up', 'out'],
    'stand': ['up', 'out'],
    'sit': ['down', 'up'],
    'lie': ['down'],
    'wake': ['up'],
    'shut': ['up', 'down'],
    'break': ['down', 'up', 'out'],
    'carry': ['on', 'out'],
    'find': ['out'],
    'figure': ['out'],
    'work': ['out'],
    'point': ['out'],
}

for verb, particles in phrasal_verbs.items():
    for particle in particles:
        cursor.execute('INSERT OR IGNORE INTO phrasal_verbs (verb, particle) VALUES (?, ?)', 
                      (verb, particle))
print(f"Inserted {cursor.rowcount} phrasal verbs")

# ============================================
# POPULATE PROTECTED PHRASES
# ============================================
protected_phrases = [
    # Fixed expressions
    ('of course', 'fixed_expression'),
    ('at once', 'fixed_expression'),
    ('at last', 'fixed_expression'),
    ('at first', 'fixed_expression'),
    ('at all', 'fixed_expression'),
    ('at least', 'fixed_expression'),
    ('at hand', 'fixed_expression'),
    ('at home', 'fixed_expression'),
    ('in fact', 'fixed_expression'),
    ('in front of', 'fixed_expression'),
    ('in spite of', 'fixed_expression'),
    ('in order to', 'fixed_expression'),
    ('as well as', 'fixed_expression'),
    ('as if', 'fixed_expression'),
    ('as soon as', 'fixed_expression'),
    ('so that', 'fixed_expression'),
    ('such as', 'fixed_expression'),
    ('a great deal', 'fixed_expression'),
    ('a little bit', 'fixed_expression'),
    ('a long time', 'fixed_expression'),
    ('a short time', 'fixed_expression'),
    ('by and by', 'fixed_expression'),
    ('little by little', 'fixed_expression'),
    ('one by one', 'fixed_expression'),
    ('side by side', 'fixed_expression'),
    ('all at once', 'fixed_expression'),
    ('all of a sudden', 'fixed_expression'),
    ('once upon a time', 'fixed_expression'),
    ('made up his mind', 'fixed_expression'),
    ('made up her mind', 'fixed_expression'),
    ('made up their minds', 'fixed_expression'),
    ('how do you do', 'fixed_expression'),
    ('thank goodness', 'fixed_expression'),
    ('no longer', 'fixed_expression'),
    ('no more', 'fixed_expression'),
    ('even though', 'fixed_expression'),
    ('as though', 'fixed_expression'),
    # Exclamations
    ('good gracious', 'exclamation'),
    ('goodness gracious', 'exclamation'),
    ('good heavens', 'exclamation'),
    ('my goodness', 'exclamation'),
    ('oh my', 'exclamation'),
    ('oh dear', 'exclamation'),
    ('dear me', 'exclamation'),
    ('well well', 'exclamation'),
    ('why not', 'exclamation'),
    ('what a', 'exclamation'),
    ('how very', 'exclamation'),
    # Greetings
    ('how do you do', 'greeting'),
    ('good morning', 'greeting'),
    ('good afternoon', 'greeting'),
    ('good evening', 'greeting'),
    ('good night', 'greeting'),
    ('good day', 'greeting'),
    ('goodbye', 'greeting'),
    ('so long', 'greeting'),
    ('farewell', 'greeting'),
]

for phrase, category in protected_phrases:
    cursor.execute('INSERT OR IGNORE INTO protected_phrases (phrase, category) VALUES (?, ?)',
                  (phrase, category))
print(f"Inserted protected phrases")

# WOZ-specific phrases
woz_phrases = [
    ('yellow brick road', 'book_specific', 'woz'),
    ('emerald city', 'book_specific', 'woz'),
    ('land of oz', 'book_specific', 'woz'),
    ('wicked witch', 'book_specific', 'woz'),
    ('good witch', 'book_specific', 'woz'),
    ('tin woodman', 'book_specific', 'woz'),
    ('cowardly lion', 'book_specific', 'woz'),
]

for phrase, category, book in woz_phrases:
    cursor.execute('INSERT OR IGNORE INTO protected_phrases (phrase, category, book) VALUES (?, ?, ?)',
                  (phrase, category, book))

# ============================================
# POPULATE VOCABULARY (Content Words)
# ============================================
vocabulary = [
    # Verbs (infinitives)
    ('come', 'venir', 'verb', None, 0),
    ('make', 'hacer', 'verb', None, 0),
    ('look', 'mirar', 'verb', None, 0),
    ('see', 'ver', 'verb', None, 0),
    ('go', 'ir', 'verb', None, 0),
    ('find', 'encontrar', 'verb', None, 0),
    ('think', 'pensar', 'verb', None, 0),
    ('know', 'saber', 'verb', None, 0),
    ('take', 'tomar', 'verb', None, 0),
    ('give', 'dar', 'verb', None, 0),
    ('tell', 'decir', 'verb', None, 0),
    ('walk', 'caminar', 'verb', None, 0),
    ('call', 'llamar', 'verb', None, 0),
    ('carry', 'llevar', 'verb', None, 0),
    ('live', 'vivir', 'verb', None, 0),
    ('try', 'intentar', 'verb', None, 0),
    ('feel', 'sentir', 'verb', None, 0),
    ('send', 'enviar', 'verb', None, 0),
    ('sleep', 'dormir', 'verb', None, 0),
    ('open', 'abrir', 'verb', None, 0),
    ('return', 'regresar', 'verb', None, 0),
    ('pass', 'pasar', 'verb', None, 0),
    ('run', 'correr', 'verb', None, 0),
    ('get', 'conseguir', 'verb', None, 0),
    ('thank', 'agradecer', 'verb', None, 0),
    ('cross', 'cruzar', 'verb', None, 0),
    ('keep', 'mantener', 'verb', None, 0),
    ('ask', 'preguntar', 'verb', None, 0),
    ('rest', 'descansar', 'verb', None, 0),
    ('work', 'trabajar', 'verb', None, 0),
    ('say', 'decir', 'verb', None, 0),
    ('use', 'usar', 'verb', None, 0),
    ('cut', 'cortar', 'verb', None, 0),
    ('hurt', 'lastimar', 'verb', None, 0),
    ('suppose', 'suponer', 'verb', None, 0),
    # Nouns (singular)
    ('girl', 'niña', 'noun', 'f', 0),
    ('man', 'hombre', 'noun', 'm', 0),
    ('woman', 'mujer', 'noun', 'f', 0),
    ('child', 'niño', 'noun', 'm', 0),
    ('people', 'gente', 'noun', 'f', 0),
    ('house', 'casa', 'noun', 'f', 0),
    ('room', 'habitación', 'noun', 'f', 0),
    ('door', 'puerta', 'noun', 'f', 0),
    ('floor', 'suelo', 'noun', 'm', 0),
    ('bed', 'cama', 'noun', 'f', 0),
    ('head', 'cabeza', 'noun', 'f', 0),
    ('face', 'cara', 'noun', 'f', 0),
    ('hand', 'mano', 'noun', 'f', 0),
    ('heart', 'corazón', 'noun', 'm', 0),
    ('body', 'cuerpo', 'noun', 'm', 0),
    ('mouth', 'boca', 'noun', 'f', 0),
    ('neck', 'cuello', 'noun', 'm', 0),
    ('friend', 'amigo', 'noun', 'm', 0),
    ('witch', 'bruja', 'noun', 'f', 0),
    ('lion', 'león', 'noun', 'm', 0),
    ('road', 'camino', 'noun', 'm', 0),
    ('way', 'camino', 'noun', 'm', 0),
    ('city', 'ciudad', 'noun', 'f', 0),
    ('country', 'país', 'noun', 'm', 0),
    ('land', 'tierra', 'noun', 'f', 0),
    ('forest', 'bosque', 'noun', 'm', 0),
    ('tree', 'árbol', 'noun', 'm', 0),
    ('water', 'agua', 'noun', 'f', 0),
    ('sun', 'sol', 'noun', 'm', 0),
    ('sky', 'cielo', 'noun', 'm', 0),
    ('air', 'aire', 'noun', 'm', 0),
    ('wind', 'viento', 'noun', 'm', 0),
    ('night', 'noche', 'noun', 'f', 0),
    ('day', 'día', 'noun', 'm', 0),
    ('morning', 'mañana', 'noun', 'f', 0),
    ('time', 'tiempo', 'noun', 'm', 0),
    ('thing', 'cosa', 'noun', 'f', 0),
    ('place', 'lugar', 'noun', 'm', 0),
    ('world', 'mundo', 'noun', 'm', 0),
    ('life', 'vida', 'noun', 'f', 0),
    ('voice', 'voz', 'noun', 'f', 0),
    ('word', 'palabra', 'noun', 'f', 0),
    ('name', 'nombre', 'noun', 'm', 0),
    ('corner', 'esquina', 'noun', 'f', 0),
    ('side', 'lado', 'noun', 'm', 0),
    ('wall', 'pared', 'noun', 'f', 0),
    ('window', 'ventana', 'noun', 'f', 0),
    ('palace', 'palacio', 'noun', 'm', 0),
    ('food', 'comida', 'noun', 'f', 0),
    ('dog', 'perro', 'noun', 'm', 0),
    ('bird', 'pájaro', 'noun', 'm', 0),
    ('animal', 'animal', 'noun', 'm', 0),
    ('gold', 'oro', 'noun', 'm', 0),
    ('silver', 'plata', 'noun', 'f', 0),
    ('iron', 'hierro', 'noun', 'm', 0),
    ('wood', 'madera', 'noun', 'f', 0),
    ('stone', 'piedra', 'noun', 'f', 0),
    ('straw', 'paja', 'noun', 'f', 0),
    ('brains', 'cerebro', 'noun', 'm', 0),
    ('courage', 'valor', 'noun', 'm', 0),
    ('power', 'poder', 'noun', 'm', 0),
    ('magic', 'magia', 'noun', 'f', 0),
    ('fear', 'miedo', 'noun', 'm', 0),
    ('love', 'amor', 'noun', 'm', 0),
    ('danger', 'peligro', 'noun', 'm', 0),
    ('help', 'ayuda', 'noun', 'f', 0),
    ('home', 'hogar', 'noun', 'm', 0),
    ('end', 'fin', 'noun', 'm', 0),
    ('middle', 'medio', 'noun', 'm', 0),
    ('queen', 'reina', 'noun', 'f', 0),
    ('king', 'rey', 'noun', 'm', 0),
    ('soldier', 'soldado', 'noun', 'm', 0),
    ('journey', 'viaje', 'noun', 'm', 0),
    ('wish', 'deseo', 'noun', 'm', 0),
    ('cap', 'gorro', 'noun', 'm', 0),
    ('basket', 'canasta', 'noun', 'f', 0),
    ('beast', 'bestia', 'noun', 'f', 0),
    ('castle', 'castillo', 'noun', 'm', 0),
    ('river', 'río', 'noun', 'm', 0),
    ('grass', 'hierba', 'noun', 'f', 0),
    ('mind', 'mente', 'noun', 'f', 0),
    ('throne', 'trono', 'noun', 'm', 0),
    ('axe', 'hacha', 'noun', 'f', 0),
    ('gate', 'puerta', 'noun', 'f', 0),
    ('hill', 'colina', 'noun', 'f', 0),
    ('pole', 'poste', 'noun', 'm', 0),
    ('top', 'cima', 'noun', 'f', 0),
    ('part', 'parte', 'noun', 'f', 0),
    ('farmer', 'granjero', 'noun', 'm', 0),
    ('desert', 'desierto', 'noun', 'm', 0),
    ('china', 'porcelana', 'noun', 'f', 0),
    ('guardian', 'guardián', 'noun', 'm', 0),
    ('cyclone', 'ciclón', 'noun', 'm', 0),
    ('color', 'color', 'noun', 'm', 0),
    ('coward', 'cobarde', 'noun', 'm', 0),
    ('command', 'orden', 'noun', 'f', 0),
    ('wizard', 'mago', 'noun', 'm', 0),
    ('west', 'oeste', 'noun', 'm', 0),
    ('east', 'este', 'noun', 'm', 0),
    ('south', 'sur', 'noun', 'm', 0),
    ('north', 'norte', 'noun', 'm', 0),
    ('course', 'curso', 'noun', 'm', 0),
    ('ground', 'suelo', 'noun', 'm', 0),
    ('balloon', 'globo', 'noun', 'm', 0),
    ('moment', 'momento', 'noun', 'm', 0),
    ('tail', 'cola', 'noun', 'f', 0),
    # Nouns (plural)
    ('heads', 'cabezas', 'noun', 'f', 1),
    ('eyes', 'ojos', 'noun', 'm', 1),
    ('hands', 'manos', 'noun', 'f', 1),
    ('feet', 'pies', 'noun', 'm', 1),
    ('arms', 'brazos', 'noun', 'm', 1),
    ('legs', 'piernas', 'noun', 'f', 1),
    ('friends', 'amigos', 'noun', 'm', 1),
    ('witches', 'brujas', 'noun', 'f', 1),
    ('trees', 'árboles', 'noun', 'm', 1),
    ('times', 'veces', 'noun', 'f', 1),
    ('things', 'cosas', 'noun', 'f', 1),
    ('words', 'palabras', 'noun', 'f', 1),
    ('walls', 'paredes', 'noun', 'f', 1),
    ('birds', 'pájaros', 'noun', 'm', 1),
    ('animals', 'animales', 'noun', 'm', 1),
    ('monkeys', 'monos', 'noun', 'm', 1),
    ('soldiers', 'soldados', 'noun', 'm', 1),
    ('shoes', 'zapatos', 'noun', 'm', 1),
    ('beasts', 'bestias', 'noun', 'f', 1),
    ('flowers', 'flores', 'noun', 'f', 1),
    ('mice', 'ratones', 'noun', 'm', 1),
    ('gates', 'puertas', 'noun', 'f', 1),
    ('branches', 'ramas', 'noun', 'f', 1),
    ('travelers', 'viajeros', 'noun', 'm', 1),
    ('joints', 'articulaciones', 'noun', 'f', 1),
    ('others', 'otros', 'noun', 'm', 1),
    # Adjectives
    ('small', 'pequeño', 'adjective', None, 0),
    ('big', 'grande', 'adjective', None, 0),
    ('great', 'gran', 'adjective', None, 0),
    ('good', 'bueno', 'adjective', None, 0),
    ('bad', 'malo', 'adjective', None, 0),
    ('old', 'viejo', 'adjective', None, 0),
    ('new', 'nuevo', 'adjective', None, 0),
    ('long', 'largo', 'adjective', None, 0),
    ('short', 'corto', 'adjective', None, 0),
    ('high', 'alto', 'adjective', None, 0),
    ('low', 'bajo', 'adjective', None, 0),
    ('dark', 'oscuro', 'adjective', None, 0),
    ('bright', 'brillante', 'adjective', None, 0),
    ('beautiful', 'hermoso', 'adjective', None, 0),
    ('pretty', 'bonito', 'adjective', None, 0),
    ('happy', 'feliz', 'adjective', None, 0),
    ('sad', 'triste', 'adjective', None, 0),
    ('afraid', 'asustado', 'adjective', None, 0),
    ('strong', 'fuerte', 'adjective', None, 0),
    ('weak', 'débil', 'adjective', None, 0),
    ('hard', 'duro', 'adjective', None, 0),
    ('soft', 'suave', 'adjective', None, 0),
    ('full', 'lleno', 'adjective', None, 0),
    ('empty', 'vacío', 'adjective', None, 0),
    ('true', 'verdadero', 'adjective', None, 0),
    ('false', 'falso', 'adjective', None, 0),
    ('strange', 'extraño', 'adjective', None, 0),
    ('wonderful', 'maravilloso', 'adjective', None, 0),
    ('terrible', 'terrible', 'adjective', None, 0),
    ('safe', 'seguro', 'adjective', None, 0),
    ('dangerous', 'peligroso', 'adjective', None, 0),
    ('wicked', 'malvado', 'adjective', None, 0),
    ('green', 'verde', 'adjective', None, 0),
    ('white', 'blanco', 'adjective', None, 0),
    ('black', 'negro', 'adjective', None, 0),
    ('red', 'rojo', 'adjective', None, 0),
    ('blue', 'azul', 'adjective', None, 0),
    ('yellow', 'amarillo', 'adjective', None, 0),
    ('golden', 'dorado', 'adjective', None, 0),
    ('gray', 'gris', 'adjective', None, 0),
    ('sharp', 'afilado', 'adjective', None, 0),
    ('thick', 'grueso', 'adjective', None, 0),
    ('thin', 'delgado', 'adjective', None, 0),
    ('heavy', 'pesado', 'adjective', None, 0),
    ('light', 'ligero', 'adjective', None, 0),
    ('dead', 'muerto', 'adjective', None, 0),
    ('alive', 'vivo', 'adjective', None, 0),
    ('rich', 'rico', 'adjective', None, 0),
    ('poor', 'pobre', 'adjective', None, 0),
    ('sweet', 'dulce', 'adjective', None, 0),
    ('free', 'libre', 'adjective', None, 0),
    ('ready', 'listo', 'adjective', None, 0),
    ('sure', 'seguro', 'adjective', None, 0),
    ('sorry', 'arrepentido', 'adjective', None, 0),
    ('glad', 'contento', 'adjective', None, 0),
    ('brave', 'valiente', 'adjective', None, 0),
    ('young', 'joven', 'adjective', None, 0),
    ('tiny', 'diminuto', 'adjective', None, 0),
    ('huge', 'enorme', 'adjective', None, 0),
    ('wild', 'salvaje', 'adjective', None, 0),
    ('fierce', 'feroz', 'adjective', None, 0),
    ('same', 'mismo', 'adjective', None, 0),
    ('different', 'diferente', 'adjective', None, 0),
    ('easy', 'fácil', 'adjective', None, 0),
    ('difficult', 'difícil', 'adjective', None, 0),
    ('fast', 'rápido', 'adjective', None, 0),
    ('slow', 'lento', 'adjective', None, 0),
    ('asleep', 'dormido', 'adjective', None, 0),
    ('awake', 'despierto', 'adjective', None, 0),
    ('hungry', 'hambriento', 'adjective', None, 0),
    ('little', 'pequeño', 'adjective', None, 0),  # Note: also homograph
    # Adverbs
    ('well', 'bien', 'adverb', None, 0),
    ('soon', 'pronto', 'adverb', None, 0),
    ('now', 'ahora', 'adverb', None, 0),
    ('never', 'nunca', 'adverb', None, 0),
    ('always', 'siempre', 'adverb', None, 0),
    ('again', 'otra vez', 'adverb', None, 0),
    ('away', 'lejos', 'adverb', None, 0),
    ('still', 'todavía', 'adverb', None, 0),
    ('almost', 'casi', 'adverb', None, 0),
    ('enough', 'suficiente', 'adverb', None, 0),
    ('together', 'juntos', 'adverb', None, 0),
    ('quickly', 'rápidamente', 'adverb', None, 0),
    ('easily', 'fácilmente', 'adverb', None, 0),
    ('much', 'mucho', 'adverb', None, 0),
    ('more', 'más', 'adverb', None, 0),
    ('most', 'más', 'adverb', None, 0),
    # Numbers
    ('one', 'uno', 'number', None, 0),
    ('two', 'dos', 'number', None, 0),
    ('three', 'tres', 'number', None, 0),
    ('four', 'cuatro', 'number', None, 0),
    ('first', 'primero', 'number', None, 0),
    ('second', 'segundo', 'number', None, 0),
    ('last', 'último', 'number', None, 0),
    # Pronouns/determiners
    ('nothing', 'nada', 'pronoun', None, 0),
    ('something', 'algo', 'pronoun', None, 0),
    ('everything', 'todo', 'pronoun', None, 0),
    ('anyone', 'alguien', 'pronoun', None, 0),
    ('someone', 'alguien', 'pronoun', None, 0),
]

for english, spanish, pos, gender, is_plural in vocabulary:
    cursor.execute('''INSERT OR IGNORE INTO vocabulary 
                     (english, spanish, pos, gender, is_plural) 
                     VALUES (?, ?, ?, ?, ?)''',
                  (english, spanish, pos, gender, is_plural))
print(f"Inserted vocabulary entries")

# ============================================
# POPULATE GENDERED ADJECTIVES
# ============================================
gendered_adjectives = [
    ('pequeño', 'pequeña'), ('grande', 'grande'), ('gran', 'gran'),
    ('bueno', 'buena'), ('malo', 'mala'), ('viejo', 'vieja'), ('nuevo', 'nueva'),
    ('largo', 'larga'), ('corto', 'corta'), ('alto', 'alta'), ('bajo', 'baja'),
    ('oscuro', 'oscura'), ('brillante', 'brillante'), ('hermoso', 'hermosa'),
    ('bonito', 'bonita'), ('feliz', 'feliz'), ('triste', 'triste'),
    ('asustado', 'asustada'), ('fuerte', 'fuerte'), ('débil', 'débil'),
    ('duro', 'dura'), ('suave', 'suave'), ('lleno', 'llena'), ('vacío', 'vacía'),
    ('verdadero', 'verdadera'), ('falso', 'falsa'), ('extraño', 'extraña'),
    ('maravilloso', 'maravillosa'), ('terrible', 'terrible'),
    ('seguro', 'segura'), ('peligroso', 'peligrosa'), ('malvado', 'malvada'),
    ('verde', 'verde'), ('blanco', 'blanca'), ('negro', 'negra'),
    ('rojo', 'roja'), ('azul', 'azul'), ('amarillo', 'amarilla'),
    ('dorado', 'dorada'), ('gris', 'gris'), ('afilado', 'afilada'),
    ('grueso', 'gruesa'), ('delgado', 'delgada'), ('pesado', 'pesada'),
    ('ligero', 'ligera'), ('muerto', 'muerta'), ('vivo', 'viva'),
    ('rico', 'rica'), ('pobre', 'pobre'), ('dulce', 'dulce'), ('libre', 'libre'),
    ('listo', 'lista'), ('arrepentido', 'arrepentida'), ('contento', 'contenta'),
    ('valiente', 'valiente'), ('joven', 'joven'), ('diminuto', 'diminuta'),
    ('enorme', 'enorme'), ('salvaje', 'salvaje'), ('feroz', 'feroz'),
    ('mismo', 'misma'), ('diferente', 'diferente'), ('fácil', 'fácil'),
    ('difícil', 'difícil'), ('rápido', 'rápida'), ('lento', 'lenta'),
    ('dormido', 'dormida'), ('despierto', 'despierta'), ('hambriento', 'hambrienta'),
    ('último', 'última'), ('primero', 'primera'), ('segundo', 'segunda'),
    ('mucho', 'mucha'), ('poco', 'poca'),
]

for masc, fem in gendered_adjectives:
    cursor.execute('INSERT OR IGNORE INTO gendered_adjectives (masculine, feminine) VALUES (?, ?)',
                  (masc, fem))
print(f"Inserted gendered adjectives")

# ============================================
# POPULATE FUNCTION WORDS (Pass 2)
# ============================================
function_words = [
    ('i', 'yo', 'pronoun', 2),
    ('you', 'tú', 'pronoun', 4),
    ('what', 'qué', 'question', 6),
    ('where', 'dónde', 'question', 8),
    ('who', 'quién', 'question', 10),
    ('here', 'aquí', 'adverb', 12),
    ('there', 'allí', 'adverb', 14),
    ('yes', 'sí', 'adverb', 16),
    ('no', 'no', 'adverb', 18),
    ('he', 'él', 'pronoun', 38),
    ('she', 'ella', 'pronoun', 40),
    ('we', 'nosotros', 'pronoun', 42),
    ('they', 'ellos', 'pronoun', 44),
    ('when', 'cuándo', 'question', 46),
    ('why', 'por qué', 'question', 48),
    ('how', 'cómo', 'question', 50),
    ('but', 'pero', 'conjunction', 52),
    ('because', 'porque', 'conjunction', 54),
    ('very', 'muy', 'adverb', 56),
    ('if', 'si', 'conjunction', 74),
    ('then', 'entonces', 'adverb', 76),
    ('to', 'a', 'preposition', 78),
    ('with', 'con', 'preposition', 80),
    ('for', 'para', 'preposition', 82),
    ('from', 'de', 'preposition', 84),
    ('in', 'en', 'preposition', 86),
    ('want', 'querer', 'verb', 110),
    ('wants', 'querer', 'verb', 112),
    ('can', 'poder', 'verb', 114),
    ('have', 'tener', 'verb', 116),
    ('has', 'tener', 'verb', 118),
    ('am', 'ser/estar', 'verb', 146),
    ('is', 'ser/estar', 'verb', 148),
    ('are', 'ser/estar', 'verb', 150),
    ('not', 'no', 'adverb', 152),
]

for english, spanish, word_type, segment in function_words:
    cursor.execute('''INSERT OR IGNORE INTO function_words 
                     (english, spanish, word_type, activation_segment) 
                     VALUES (?, ?, ?, ?)''',
                  (english, spanish, word_type, segment))
print(f"Inserted function words")

# ============================================
# POPULATE EXCLUDED WORDS
# ============================================
excluded_words = [
    # Characters
    ('dorothy', 'character', 'woz'),
    ('toto', 'character', 'woz'),
    ('scarecrow', 'character', 'woz'),
    ('woodman', 'character', 'woz'),
    ('oz', 'character', 'woz'),
    ('glinda', 'character', 'woz'),
    ('boq', 'character', 'woz'),
    ('nick', 'character', 'woz'),
    ('chopper', 'character', 'woz'),
    ('henry', 'character', 'woz'),
    ('em', 'character', 'woz'),
    # Places
    ('kansas', 'place', 'woz'),
    ('munchkin', 'place', 'woz'),
    ('munchkins', 'place', 'woz'),
    ('quadling', 'place', 'woz'),
    ('quadlings', 'place', 'woz'),
    ('winkie', 'place', 'woz'),
    ('winkies', 'place', 'woz'),
    ('gillikin', 'place', 'woz'),
    ('gillikins', 'place', 'woz'),
    ('emerald', 'place', 'woz'),
    # Interjections
    ('oh', 'interjection', 'all'),
    ('ah', 'interjection', 'all'),
]

for word, category, book in excluded_words:
    cursor.execute('INSERT OR IGNORE INTO excluded_words (word, category, book) VALUES (?, ?, ?)',
                  (word, category, book))
print(f"Inserted excluded words")

# ============================================
# POPULATE HOMOGRAPHS
# ============================================
homographs = [
    ('like', 'comparison', 'como', r'\b(looks?|sounds?|feels?|seems?|tastes?)\s+like\b', 10),
    ('like', 'verb', None, r'\b(i|you|we|they|would|to)\s+like\b', 5),
    ('back', 'return', 'de vuelta', r'\bback\s+(to|into|through|from|home|again)\b', 10),
    ('back', 'body_part', 'espalda', r'\b(his|her|my|your|the)\s+back\b', 5),
    ('left', 'direction', 'izquierda', r'\b(on|to|at|the)\s+left\b', 10),
    ('left', 'departed', 'se fue', r'\bhad\s+left\b', 5),
    ('right', 'direction', 'derecha', r'\b(on|to|at|the)\s+right\b', 10),
    ('right', 'correct', 'correcto', r'\b(that\'s|you\'re|is|was|all)\s+right\b', 5),
    ('little', 'size', 'pequeño', r'\blittle\s+(girl|boy|dog|house|man|woman|child)\b', 10),
    ('little', 'quantity', 'poco', r'\ba\s+little\b(?!\s+(girl|boy|dog))', 5),
]

for english, meaning_type, spanish, pattern, priority in homographs:
    cursor.execute('''INSERT OR IGNORE INTO homographs 
                     (english, meaning_type, spanish, pattern, priority) 
                     VALUES (?, ?, ?, ?, ?)''',
                  (english, meaning_type, spanish, pattern, priority))
print(f"Inserted homographs")

# ============================================
# POPULATE SUBJECT MAPPING
# ============================================
subject_mapping = [
    ('i', 'yo'), ('you', 'tú'), ('he', 'él'), ('she', 'ella'), ('it', 'él'),
    ('we', 'nosotros'), ('they', 'ellos'),
    ('dorothy', 'ella'), ('toto', 'él'), ('scarecrow', 'él'),
    ('lion', 'él'), ('woodman', 'él'), ('witch', 'ella'), ('oz', 'él'),
]

for english, spanish in subject_mapping:
    cursor.execute('INSERT OR IGNORE INTO subject_mapping (english, spanish_pronoun) VALUES (?, ?)',
                  (english, spanish))
print(f"Inserted subject mappings")

# ============================================
# POPULATE ESTAR TRIGGERS
# ============================================
estar_triggers = [
    'happy', 'sad', 'afraid', 'tired', 'hungry', 'ready', 'sure',
    'glad', 'sorry', 'asleep', 'awake', 'angry', 'worried', 'sick',
    'lost', 'safe', 'alone', 'busy', 'free', 'full', 'empty', 
    'here', 'there', 'aquí', 'allí'
]

for word in estar_triggers:
    cursor.execute('INSERT OR IGNORE INTO estar_triggers (word) VALUES (?)', (word,))
print(f"Inserted estar triggers")

# ============================================
# POPULATE ENGLISH PAST TENSE
# ============================================
english_past_tense = [
    # Full conjugation verbs
    ('said', 'decir', 0),
    ('told', 'decir', 0),
    ('went', 'ir', 0),
    ('saw', 'ver', 0),
    ('thought', 'pensar', 0),
    ('came', 'venir', 0),
    ('found', 'encontrar', 0),
    ('gave', 'dar', 0),
    ('took', 'tomar', 0),
    ('ran', 'correr', 0),
    ('asked', 'preguntar', 0),
    ('answered', 'responder', 0),
    ('replied', 'responder', 0),
    ('looked', 'mirar', 0),
    ('called', 'llamar', 0),
    ('cried', 'gritar', 0),
    ('began', 'comenzar', 0),
    ('fell', 'caer', 0),
    ('put', 'poner', 0),
    ('sat', 'sentarse', 0),
    ('let', 'dejar', 0),
    ('carried', 'llevar', 0),
    ('flew', 'volar', 0),
    ('heard', 'oír', 0),
    ('felt', 'sentir', 0),
    ('brought', 'traer', 0),
    ('opened', 'abrir', 0),
    ('passed', 'pasar', 0),
    ('stopped', 'parar', 0),
    ('followed', 'seguir', 0),
    ('entered', 'entrar', 0),
    # 3rd person only verbs
    ('stood', 'ponerse de pie', 1),
    ('turned', 'girar', 1),
    ('seemed', 'parecer', 1),
    ('helped', 'ayudar', 1),
    ('killed', 'matar', 1),
    ('lived', 'vivir', 1),
    ('tried', 'intentar', 1),
    ('kept', 'mantener', 1),
    ('spoke', 'hablar', 1),
    ('held', 'sostener', 1),
    ('sent', 'enviar', 1),
    ('saved', 'salvar', 1),
    ('caught', 'atrapar', 1),
    ('slept', 'dormir', 1),
    ('lay', 'yacer', 1),
    ('reached', 'llegar', 1),
    ('returned', 'regresar', 1),
    ('started', 'empezar', 1),
    ('got', 'conseguir', 1),
    ('wanted', 'querer', 1),
    ('covered', 'cubrir', 1),
    ('thanked', 'agradecer', 1),
    ('exclaimed', 'exclamar', 1),
    ('became', 'convertirse', 1),
    ('lost', 'perder', 1),
    ('declared', 'declarar', 1),
    ('painted', 'pintar', 1),
    ('knew', 'saber', 1),
]

for english, infinitive, third_only in english_past_tense:
    cursor.execute('''INSERT OR IGNORE INTO english_past_tense 
                     (english, infinitive_spanish, third_person_only) 
                     VALUES (?, ?, ?)''',
                  (english, infinitive, third_only))
print(f"Inserted English past tense mappings")

# Commit and close
conn.commit()

# Print summary
print("\n" + "=" * 50)
print("DATABASE SUMMARY")
print("=" * 50)

tables = [
    'phrasal_verbs', 'protected_phrases', 'vocabulary', 'gendered_adjectives',
    'function_words', 'excluded_words', 'homographs', 'subject_mapping',
    'estar_triggers', 'english_past_tense'
]

for table in tables:
    cursor.execute(f'SELECT COUNT(*) FROM {table}')
    count = cursor.fetchone()[0]
    print(f"  {table}: {count} rows")

conn.close()

print(f"\nDatabase saved: {DB_PATH}")
