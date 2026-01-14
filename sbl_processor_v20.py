#!/usr/bin/env python3
"""
StoryBridge Processor v20.0

FIXES from v19:
1. Spanish adjective-noun word order (pequeño niña → niña pequeña)
2. No adjacent glossed words (suppress second gloss)
3. Remove bold from new introductions (consistency)
4. Suppress "to" before Spanish infinitives (to ver → ver)
5. Phrasal verb protection (put on stays English)

NEW in v20:
6. External protected phrases database (sbl_protected_phrases.json)
"""

import re
import json
from collections import Counter
from datetime import datetime, timezone

print("=" * 70)
print("STORYBRIDGE PROCESSOR v20.0 - PROTECTED PHRASES DATABASE")
print("=" * 70)

SEGMENT_SIZE = 112
SEGMENTS_PER_WAVE = 36
INTRO_SEGMENTS_PER_WAVE = 27
GLOSS_ENCOUNTERS = 5
RE_GLOSS_GAP = 3000

# Load protected phrases database
print("\nLoading protected phrases database...")
with open('/home/claude/sbl_protected_phrases.json', 'r') as f:
    PROTECTED_PHRASES = json.load(f)

# Build lookup structures from the database
PHRASAL_VERB_BASES = PROTECTED_PHRASES['phrasal_verbs']['entries']
FIXED_EXPRESSIONS = set(e.lower() for e in PROTECTED_PHRASES['fixed_expressions']['entries'])
EXCLAMATIONS = set(e.lower() for e in PROTECTED_PHRASES['exclamations']['entries'])
GREETINGS = set(e.lower() for e in PROTECTED_PHRASES['greetings_farewells']['entries'])
WOZ_SPECIFIC = set(e.lower() for e in PROTECTED_PHRASES['woz_specific']['entries'])

# Combine all multi-word protected phrases for lookahead
ALL_PROTECTED_PHRASES = FIXED_EXPRESSIONS | EXCLAMATIONS | GREETINGS | WOZ_SPECIFIC

# Build a set of phrase starters for quick lookup
PHRASE_STARTERS = set()
for phrase in ALL_PROTECTED_PHRASES:
    words = phrase.split()
    if words:
        PHRASE_STARTERS.add(words[0])

print(f"  Phrasal verbs: {len(PHRASAL_VERB_BASES)} base verbs")
print(f"  Fixed expressions: {len(FIXED_EXPRESSIONS)}")
print(f"  Exclamations: {len(EXCLAMATIONS)}")
print(f"  Greetings/farewells: {len(GREETINGS)}")
print(f"  WOZ-specific: {len(WOZ_SPECIFIC)}")
print(f"  Total protected phrases: {len(ALL_PROTECTED_PHRASES)}")

# English verbs that translate to Spanish INFINITIVES
ENGLISH_VERBS_TO_INFINITIVES = {
    'come': 'venir', 'make': 'hacer', 'look': 'mirar', 'see': 'ver', 'go': 'ir',
    'find': 'encontrar', 'think': 'pensar', 'know': 'saber', 'take': 'tomar',
    'give': 'dar', 'tell': 'decir', 'walk': 'caminar', 'call': 'llamar',
    'carry': 'llevar', 'live': 'vivir', 'try': 'intentar', 'feel': 'sentir',
    'send': 'enviar', 'sleep': 'dormir', 'open': 'abrir', 'return': 'regresar',
    'pass': 'pasar', 'run': 'correr', 'get': 'conseguir', 'thank': 'agradecer',
    'cross': 'cruzar', 'keep': 'mantener', 'ask': 'preguntar', 'rest': 'descansar',
    'work': 'trabajar', 'say': 'decir', 'use': 'usar', 'cut': 'cortar',
    'hurt': 'lastimar', 'suppose': 'suponer',
}

SUBJECT_MAP = {
    'i': 'yo', 'you': 'tú', 'he': 'él', 'she': 'ella', 'it': 'él',
    'we': 'nosotros', 'they': 'ellos',
    'dorothy': 'ella', 'toto': 'él', 'scarecrow': 'él',
    'lion': 'él', 'woodman': 'él', 'witch': 'ella', 'oz': 'él',
}

PLURAL_NOUN_SUBJECTS = {
    'travelers', 'viajeros', 'monkeys', 'monos', 'soldiers', 'soldados',
    'friends', 'amigos', 'trees', 'árboles', 'animals', 'animales',
    'mice', 'ratones', 'birds', 'pájaros', 'beasts', 'bestias',
    'people', 'witches', 'brujas', 'others', 'otros',
}

# English adjectives that translate to Spanish
ENGLISH_ADJECTIVES = {
    'small', 'little', 'big', 'great', 'good', 'bad', 'old', 'new',
    'long', 'short', 'high', 'low', 'dark', 'bright', 'beautiful',
    'pretty', 'happy', 'sad', 'afraid', 'strong', 'weak', 'hard', 'soft',
    'full', 'empty', 'true', 'false', 'strange', 'wonderful', 'terrible',
    'safe', 'dangerous', 'wicked', 'green', 'white', 'black', 'red',
    'blue', 'yellow', 'golden', 'gray', 'sharp', 'thick', 'thin',
    'heavy', 'light', 'dead', 'alive', 'rich', 'poor', 'sweet', 'free',
    'ready', 'sure', 'sorry', 'glad', 'brave', 'young', 'tiny', 'huge',
    'wild', 'fierce', 'same', 'different', 'easy', 'difficult', 'fast', 'slow',
}

# English nouns that translate to Spanish  
ENGLISH_NOUNS = {
    'girl', 'man', 'woman', 'child', 'people', 'house', 'room', 'door',
    'floor', 'bed', 'head', 'heads', 'eyes', 'face', 'hand', 'hands',
    'heart', 'feet', 'arm', 'arms', 'body', 'mouth', 'neck', 'legs',
    'friend', 'friends', 'witch', 'witches', 'lion', 'road', 'way', 'city',
    'country', 'land', 'forest', 'tree', 'trees', 'water', 'sun', 'sky',
    'air', 'wind', 'night', 'day', 'morning', 'time', 'times', 'thing',
    'things', 'place', 'world', 'life', 'voice', 'word', 'words', 'name',
    'corner', 'side', 'wall', 'walls', 'window', 'palace', 'food', 'dog',
    'bird', 'birds', 'animal', 'animals', 'gold', 'silver', 'iron', 'wood',
    'stone', 'straw', 'brains', 'courage', 'power', 'magic', 'fear', 'love',
    'danger', 'help', 'home', 'end', 'middle', 'monkeys', 'queen', 'king',
    'soldier', 'soldiers', 'shoes', 'journey', 'wish', 'cap', 'basket',
    'beast', 'beasts', 'flowers', 'castle', 'river', 'grass', 'mind',
    'throne', 'axe', 'mice', 'gates', 'gate', 'hill', 'pole', 'top',
    'part', 'farmer', 'desert', 'china', 'guardian', 'cyclone', 'color',
    'coward', 'command', 'wizard', 'west', 'east', 'south', 'north',
    'course', 'ground', 'branches', 'balloon', 'travelers', 'joints',
    'moment', 'others', 'tail',
}

# Adjectives that change -o to -a for feminine
GENDERED_ADJECTIVES = {
    'pequeño': 'pequeña', 'grande': 'grande', 'gran': 'gran',
    'bueno': 'buena', 'malo': 'mala', 'viejo': 'vieja', 'nuevo': 'nueva',
    'largo': 'larga', 'corto': 'corta', 'alto': 'alta', 'bajo': 'baja',
    'oscuro': 'oscura', 'brillante': 'brillante', 'hermoso': 'hermosa',
    'bonito': 'bonita', 'feliz': 'feliz', 'triste': 'triste',
    'asustado': 'asustada', 'fuerte': 'fuerte', 'débil': 'débil',
    'duro': 'dura', 'suave': 'suave', 'lleno': 'llena', 'vacío': 'vacía',
    'verdadero': 'verdadera', 'falso': 'falsa', 'extraño': 'extraña',
    'maravilloso': 'maravillosa', 'terrible': 'terrible',
    'seguro': 'segura', 'peligroso': 'peligrosa', 'malvado': 'malvada',
    'verde': 'verde', 'blanco': 'blanca', 'negro': 'negra',
    'rojo': 'roja', 'azul': 'azul', 'amarillo': 'amarilla',
    'dorado': 'dorada', 'gris': 'gris', 'afilado': 'afilada',
    'grueso': 'gruesa', 'delgado': 'delgada', 'pesado': 'pesada',
    'ligero': 'ligera', 'muerto': 'muerta', 'vivo': 'viva',
    'rico': 'rica', 'pobre': 'pobre', 'dulce': 'dulce', 'libre': 'libre',
    'listo': 'lista', 'arrepentido': 'arrepentida', 'contento': 'contenta',
    'valiente': 'valiente', 'joven': 'joven', 'diminuto': 'diminuta',
    'enorme': 'enorme', 'salvaje': 'salvaje', 'feroz': 'feroz',
    'mismo': 'misma', 'diferente': 'diferente', 'fácil': 'fácil',
    'difícil': 'difícil', 'rápido': 'rápida', 'lento': 'lenta',
    'dormido': 'dormida', 'despierto': 'despierta', 'hambriento': 'hambrienta',
    'último': 'última', 'primero': 'primera', 'segundo': 'segunda',
    'mucho': 'mucha', 'poco': 'poca',
}

def feminize_adjective(adj_spanish, noun_spanish):
    """Make adjective agree with noun gender"""
    gender = get_gender(noun_spanish)
    if gender == 'f' and adj_spanish in GENDERED_ADJECTIVES:
        return GENDERED_ADJECTIVES[adj_spanish]
    return adj_spanish

CONJUGATIONS = {
    'ser': {'yo': 'soy', 'tú': 'eres', 'él': 'es', 'ella': 'es', 'nosotros': 'somos', 'ellos': 'son'},
    'estar': {'yo': 'estoy', 'tú': 'estás', 'él': 'está', 'ella': 'está', 'nosotros': 'estamos', 'ellos': 'están'},
    'tener': {'yo': 'tengo', 'tú': 'tienes', 'él': 'tiene', 'ella': 'tiene', 'nosotros': 'tenemos', 'ellos': 'tienen'},
    'querer': {'yo': 'quiero', 'tú': 'quieres', 'él': 'quiere', 'ella': 'quiere', 'nosotros': 'queremos', 'ellos': 'quieren'},
    'poder': {'yo': 'puedo', 'tú': 'puedes', 'él': 'puede', 'ella': 'puede', 'nosotros': 'podemos', 'ellos': 'pueden'},
}

PRETERITE = {
    'said': {'yo': 'dije', 'tú': 'dijiste', 'él': 'dijo', 'ella': 'dijo', 'nosotros': 'dijimos', 'ellos': 'dijeron'},
    'told': {'yo': 'dije', 'tú': 'dijiste', 'él': 'dijo', 'ella': 'dijo', 'nosotros': 'dijimos', 'ellos': 'dijeron'},
    'went': {'yo': 'fui', 'tú': 'fuiste', 'él': 'fue', 'ella': 'fue', 'nosotros': 'fuimos', 'ellos': 'fueron'},
    'saw': {'yo': 'vi', 'tú': 'viste', 'él': 'vio', 'ella': 'vio', 'nosotros': 'vimos', 'ellos': 'vieron'},
    'thought': {'yo': 'pensé', 'tú': 'pensaste', 'él': 'pensó', 'ella': 'pensó', 'nosotros': 'pensamos', 'ellos': 'pensaron'},
    'came': {'yo': 'vine', 'tú': 'viniste', 'él': 'vino', 'ella': 'vino', 'nosotros': 'vinimos', 'ellos': 'vinieron'},
    'found': {'yo': 'encontré', 'tú': 'encontraste', 'él': 'encontró', 'ella': 'encontró', 'nosotros': 'encontramos', 'ellos': 'encontraron'},
    'gave': {'yo': 'di', 'tú': 'diste', 'él': 'dio', 'ella': 'dio', 'nosotros': 'dimos', 'ellos': 'dieron'},
    'took': {'yo': 'tomé', 'tú': 'tomaste', 'él': 'tomó', 'ella': 'tomó', 'nosotros': 'tomamos', 'ellos': 'tomaron'},
    'ran': {'yo': 'corrí', 'tú': 'corriste', 'él': 'corrió', 'ella': 'corrió', 'nosotros': 'corrimos', 'ellos': 'corrieron'},
    'asked': {'yo': 'pregunté', 'tú': 'preguntaste', 'él': 'preguntó', 'ella': 'preguntó', 'nosotros': 'preguntamos', 'ellos': 'preguntaron'},
    'answered': {'yo': 'respondí', 'tú': 'respondiste', 'él': 'respondió', 'ella': 'respondió', 'nosotros': 'respondimos', 'ellos': 'respondieron'},
    'replied': {'yo': 'respondí', 'tú': 'respondiste', 'él': 'respondió', 'ella': 'respondió', 'nosotros': 'respondimos', 'ellos': 'respondieron'},
    'looked': {'yo': 'miré', 'tú': 'miraste', 'él': 'miró', 'ella': 'miró', 'nosotros': 'miramos', 'ellos': 'miraron'},
    'called': {'yo': 'llamé', 'tú': 'llamaste', 'él': 'llamó', 'ella': 'llamó', 'nosotros': 'llamamos', 'ellos': 'llamaron'},
    'cried': {'yo': 'grité', 'tú': 'gritaste', 'él': 'gritó', 'ella': 'gritó', 'nosotros': 'gritamos', 'ellos': 'gritaron'},
    'began': {'yo': 'comencé', 'tú': 'comenzaste', 'él': 'comenzó', 'ella': 'comenzó', 'nosotros': 'comenzamos', 'ellos': 'comenzaron'},
    'fell': {'yo': 'caí', 'tú': 'caíste', 'él': 'cayó', 'ella': 'cayó', 'nosotros': 'caímos', 'ellos': 'cayeron'},
    'put': {'yo': 'puse', 'tú': 'pusiste', 'él': 'puso', 'ella': 'puso', 'nosotros': 'pusimos', 'ellos': 'pusieron'},
    'sat': {'yo': 'me senté', 'tú': 'te sentaste', 'él': 'se sentó', 'ella': 'se sentó', 'nosotros': 'nos sentamos', 'ellos': 'se sentaron'},
    'let': {'yo': 'dejé', 'tú': 'dejaste', 'él': 'dejó', 'ella': 'dejó', 'nosotros': 'dejamos', 'ellos': 'dejaron'},
    'carried': {'yo': 'llevé', 'tú': 'llevaste', 'él': 'llevó', 'ella': 'llevó', 'nosotros': 'llevamos', 'ellos': 'llevaron'},
    'flew': {'yo': 'volé', 'tú': 'volaste', 'él': 'voló', 'ella': 'voló', 'nosotros': 'volamos', 'ellos': 'volaron'},
    'heard': {'yo': 'oí', 'tú': 'oíste', 'él': 'oyó', 'ella': 'oyó', 'nosotros': 'oímos', 'ellos': 'oyeron'},
    'felt': {'yo': 'sentí', 'tú': 'sentiste', 'él': 'sintió', 'ella': 'sintió', 'nosotros': 'sentimos', 'ellos': 'sintieron'},
    'brought': {'yo': 'traje', 'tú': 'trajiste', 'él': 'trajo', 'ella': 'trajo', 'nosotros': 'trajimos', 'ellos': 'trajeron'},
    'opened': {'yo': 'abrí', 'tú': 'abriste', 'él': 'abrió', 'ella': 'abrió', 'nosotros': 'abrimos', 'ellos': 'abrieron'},
    'passed': {'yo': 'pasé', 'tú': 'pasaste', 'él': 'pasó', 'ella': 'pasó', 'nosotros': 'pasamos', 'ellos': 'pasaron'},
    'stopped': {'yo': 'paré', 'tú': 'paraste', 'él': 'paró', 'ella': 'paró', 'nosotros': 'paramos', 'ellos': 'pararon'},
    'followed': {'yo': 'seguí', 'tú': 'seguiste', 'él': 'siguió', 'ella': 'siguió', 'nosotros': 'seguimos', 'ellos': 'siguieron'},
    'entered': {'yo': 'entré', 'tú': 'entraste', 'él': 'entró', 'ella': 'entró', 'nosotros': 'entramos', 'ellos': 'entraron'},
}

PAST_TENSE_3RD_ONLY = {
    'stood': 'se puso de pie', 'turned': 'giró', 'seemed': 'parecía',
    'helped': 'ayudó', 'killed': 'mató', 'lived': 'vivió', 'tried': 'intentó',
    'kept': 'mantuvo', 'spoke': 'habló', 'held': 'sostuvo', 'sent': 'envió',
    'saved': 'salvó', 'caught': 'atrapó', 'slept': 'durmió', 'lay': 'yacía',
    'reached': 'llegó', 'returned': 'regresó', 'started': 'empezó',
    'got': 'consiguió', 'wanted': 'quería', 'covered': 'cubrió',
    'thanked': 'agradeció', 'exclaimed': 'exclamó', 'became': 'se convirtió',
    'lost': 'perdió', 'declared': 'declaró', 'painted': 'pintó', 'knew': 'sabía',
}

ESTAR_TRIGGERS = {'happy', 'sad', 'afraid', 'tired', 'hungry', 'ready', 'sure',
    'glad', 'sorry', 'asleep', 'awake', 'angry', 'worried', 'sick',
    'lost', 'safe', 'alone', 'busy', 'free', 'full', 'empty', 'here', 'there', 'aquí', 'allí'}

CONTENT_TRANSLATIONS = {
    'come': 'venir', 'make': 'hacer', 'look': 'mirar', 'see': 'ver', 'go': 'ir',
    'find': 'encontrar', 'think': 'pensar', 'know': 'saber', 'take': 'tomar',
    'give': 'dar', 'tell': 'decir', 'walk': 'caminar', 'call': 'llamar',
    'carry': 'llevar', 'live': 'vivir', 'try': 'intentar', 'feel': 'sentir',
    'send': 'enviar', 'sleep': 'dormir', 'open': 'abrir', 'return': 'regresar',
    'pass': 'pasar', 'run': 'correr', 'get': 'conseguir', 'thank': 'agradecer',
    'cross': 'cruzar', 'keep': 'mantener', 'ask': 'preguntar', 'rest': 'descansar',
    'work': 'trabajar', 'say': 'decir', 'use': 'usar', 'cut': 'cortar',
    'hurt': 'lastimar', 'suppose': 'suponer',
    'girl': 'niña', 'man': 'hombre', 'woman': 'mujer', 'child': 'niño',
    'people': 'gente', 'house': 'casa', 'room': 'habitación', 'door': 'puerta',
    'floor': 'suelo', 'bed': 'cama', 'head': 'cabeza', 'heads': 'cabezas',
    'eyes': 'ojos', 'face': 'cara', 'hand': 'mano', 'hands': 'manos',
    'heart': 'corazón', 'feet': 'pies', 'arm': 'brazo', 'arms': 'brazos',
    'body': 'cuerpo', 'mouth': 'boca', 'neck': 'cuello', 'legs': 'piernas',
    'friend': 'amigo', 'friends': 'amigos', 'witch': 'bruja', 'witches': 'brujas',
    'lion': 'león', 'road': 'camino', 'way': 'camino', 'city': 'ciudad',
    'country': 'país', 'land': 'tierra', 'forest': 'bosque', 'tree': 'árbol',
    'trees': 'árboles', 'water': 'agua', 'sun': 'sol', 'sky': 'cielo',
    'air': 'aire', 'wind': 'viento', 'night': 'noche', 'day': 'día',
    'morning': 'mañana', 'time': 'tiempo', 'times': 'veces', 'thing': 'cosa',
    'things': 'cosas', 'place': 'lugar', 'world': 'mundo', 'life': 'vida',
    'voice': 'voz', 'word': 'palabra', 'words': 'palabras', 'name': 'nombre',
    'corner': 'esquina', 'side': 'lado', 'wall': 'pared', 'walls': 'paredes',
    'window': 'ventana', 'palace': 'palacio', 'food': 'comida', 'dog': 'perro',
    'bird': 'pájaro', 'birds': 'pájaros', 'animal': 'animal', 'animals': 'animales',
    'gold': 'oro', 'silver': 'plata', 'iron': 'hierro', 'wood': 'madera',
    'stone': 'piedra', 'straw': 'paja', 'brains': 'cerebro', 'courage': 'valor',
    'power': 'poder', 'magic': 'magia', 'fear': 'miedo', 'love': 'amor',
    'danger': 'peligro', 'help': 'ayuda', 'home': 'hogar', 'end': 'fin',
    'middle': 'medio', 'monkeys': 'monos', 'queen': 'reina', 'king': 'rey',
    'soldier': 'soldado', 'soldiers': 'soldados', 'shoes': 'zapatos',
    'journey': 'viaje', 'wish': 'deseo', 'cap': 'gorro', 'basket': 'canasta',
    'beast': 'bestia', 'beasts': 'bestias', 'flowers': 'flores',
    'castle': 'castillo', 'river': 'río', 'grass': 'hierba', 'mind': 'mente',
    'throne': 'trono', 'axe': 'hacha', 'mice': 'ratones', 'gates': 'puertas',
    'gate': 'puerta', 'hill': 'colina', 'pole': 'poste', 'top': 'cima',
    'part': 'parte', 'farmer': 'granjero', 'desert': 'desierto',
    'china': 'porcelana', 'guardian': 'guardián', 'cyclone': 'ciclón',
    'color': 'color', 'coward': 'cobarde', 'command': 'orden', 'wizard': 'mago',
    'west': 'oeste', 'east': 'este', 'south': 'sur', 'north': 'norte',
    'course': 'curso', 'ground': 'suelo', 'branches': 'ramas', 'balloon': 'globo',
    'travelers': 'viajeros', 'joints': 'articulaciones', 'moment': 'momento',
    'others': 'otros', 'tail': 'cola',
    'small': 'pequeño', 'big': 'grande', 'great': 'gran',
    'good': 'bueno', 'bad': 'malo', 'old': 'viejo', 'new': 'nuevo',
    'long': 'largo', 'short': 'corto', 'high': 'alto', 'low': 'bajo',
    'dark': 'oscuro', 'bright': 'brillante', 'beautiful': 'hermoso',
    'pretty': 'bonito', 'happy': 'feliz', 'sad': 'triste', 'afraid': 'asustado',
    'strong': 'fuerte', 'weak': 'débil', 'hard': 'duro', 'soft': 'suave',
    'full': 'lleno', 'empty': 'vacío', 'true': 'verdadero', 'false': 'falso',
    'strange': 'extraño', 'wonderful': 'maravilloso', 'terrible': 'terrible',
    'safe': 'seguro', 'dangerous': 'peligroso', 'wicked': 'malvado',
    'green': 'verde', 'white': 'blanco', 'black': 'negro', 'red': 'rojo',
    'blue': 'azul', 'yellow': 'amarillo', 'golden': 'dorado', 'gray': 'gris',
    'sharp': 'afilado', 'thick': 'grueso', 'thin': 'delgado', 'heavy': 'pesado',
    'light': 'ligero', 'dead': 'muerto', 'alive': 'vivo', 'rich': 'rico',
    'poor': 'pobre', 'sweet': 'dulce', 'free': 'libre', 'ready': 'listo',
    'sure': 'seguro', 'sorry': 'arrepentido', 'glad': 'contento',
    'brave': 'valiente', 'young': 'joven', 'tiny': 'diminuto', 'huge': 'enorme',
    'wild': 'salvaje', 'fierce': 'feroz', 'same': 'mismo', 'different': 'diferente',
    'easy': 'fácil', 'difficult': 'difícil', 'fast': 'rápido', 'slow': 'lento',
    'asleep': 'dormido', 'awake': 'despierto', 'hungry': 'hambriento',
    'much': 'mucho', 'more': 'más', 'most': 'más',
    'well': 'bien', 'soon': 'pronto', 'now': 'ahora', 'never': 'nunca',
    'always': 'siempre', 'again': 'otra vez', 'away': 'lejos',
    'still': 'todavía', 'almost': 'casi', 'enough': 'suficiente',
    'together': 'juntos', 'quickly': 'rápidamente', 'easily': 'fácilmente',
    'one': 'uno', 'two': 'dos', 'three': 'tres', 'four': 'cuatro',
    'first': 'primero', 'second': 'segundo', 'last': 'último',
    'nothing': 'nada', 'something': 'algo', 'everything': 'todo',
    'anyone': 'alguien', 'someone': 'alguien',
}

NOUN_GENDERS = {
    'niña': 'f', 'mujer': 'f', 'bruja': 'f', 'casa': 'f', 'habitación': 'f',
    'puerta': 'f', 'cama': 'f', 'cabeza': 'f', 'mano': 'f', 'cara': 'f',
    'boca': 'f', 'voz': 'f', 'vida': 'f', 'cosa': 'f', 'tierra': 'f',
    'ciudad': 'f', 'noche': 'f', 'mañana': 'f', 'agua': 'f', 'piedra': 'f',
    'madera': 'f', 'paja': 'f', 'magia': 'f', 'ayuda': 'f', 'reina': 'f',
    'esquina': 'f', 'pared': 'f', 'ventana': 'f', 'comida': 'f', 'plata': 'f',
    'bestia': 'f', 'hierba': 'f', 'mente': 'f', 'hacha': 'f', 'colina': 'f',
    'parte': 'f', 'porcelana': 'f', 'orden': 'f', 'cola': 'f', 'gente': 'f',
    'cabezas': 'f', 'manos': 'f', 'piernas': 'f', 'brujas': 'f', 'cosas': 'f',
    'veces': 'f', 'paredes': 'f', 'puertas': 'f', 'bestias': 'f', 'flores': 'f',
    'ramas': 'f', 'articulaciones': 'f',
    'ojos': 'm', 'pies': 'm', 'brazos': 'm', 'amigos': 'm', 'árboles': 'm',
    'animales': 'm', 'pájaros': 'm', 'monos': 'm', 'soldados': 'm', 'zapatos': 'm',
    'ratones': 'm', 'viajeros': 'm', 'otros': 'm', 'palabras': 'f',
}

SPANISH_ADJECTIVES = {
    'pequeño', 'pequeña', 'grande', 'gran', 'bueno', 'buena', 'malo', 'mala',
    'viejo', 'vieja', 'nuevo', 'nueva', 'largo', 'larga', 'corto', 'corta',
    'alto', 'alta', 'bajo', 'baja', 'oscuro', 'oscura', 'brillante',
    'hermoso', 'hermosa', 'bonito', 'bonita', 'feliz', 'triste',
    'asustado', 'asustada', 'fuerte', 'débil', 'duro', 'dura',
    'suave', 'lleno', 'llena', 'vacío', 'vacía', 'verdadero', 'verdadera',
    'falso', 'falsa', 'extraño', 'extraña', 'maravilloso', 'maravillosa',
    'terrible', 'seguro', 'segura', 'peligroso', 'peligrosa',
    'malvado', 'malvada', 'verde', 'blanco', 'blanca', 'negro', 'negra',
    'rojo', 'roja', 'azul', 'amarillo', 'amarilla', 'dorado', 'dorada',
    'gris', 'afilado', 'afilada', 'grueso', 'gruesa', 'delgado', 'delgada',
    'pesado', 'pesada', 'ligero', 'ligera', 'muerto', 'muerta',
    'vivo', 'viva', 'rico', 'rica', 'pobre', 'dulce', 'libre',
    'listo', 'lista', 'arrepentido', 'arrepentida', 'contento', 'contenta',
    'valiente', 'joven', 'diminuto', 'diminuta', 'enorme', 'salvaje',
    'feroz', 'mismo', 'misma', 'diferente', 'fácil', 'difícil',
    'rápido', 'rápida', 'lento', 'lenta', 'dormido', 'dormida',
    'despierto', 'despierta', 'hambriento', 'hambrienta',
    'último', 'última', 'primero', 'primera', 'segundo', 'segunda',
    'más', 'mucho', 'mucha', 'poco', 'poca',
}

PARASITIC_PREPOSITIONS = {'on': 'en', 'at': 'en', 'by': 'por', 'of': 'de'}

def is_plural_spanish(word):
    w = word.lower()
    if w.endswith('s') and len(w) > 2:
        if w not in {'mes', 'país', 'vez', 'voz'}:
            return True
    return False

PASS2_SCHEDULE = {
    'i': 2, 'you': 4, 'what': 6, 'where': 8, 'who': 10,
    'here': 12, 'there': 14, 'yes': 16, 'no': 18,
    'he': 38, 'she': 40, 'we': 42, 'they': 44,
    'when': 46, 'why': 48, 'how': 50,
    'but': 52, 'because': 54, 'very': 56,
    'if': 74, 'then': 76,
    'to': 78, 'with': 80, 'for': 82, 'from': 84, 'in': 86,
    'want': 110, 'wants': 112, 'can': 114, 'have': 116, 'has': 118,
    'am': 146, 'is': 148, 'are': 150, 'not': 152,
}

PASS2_SIMPLE = {
    'here': 'aquí', 'there': 'allí', 'yes': 'sí', 'no': 'no',
    'but': 'pero', 'because': 'porque', 'very': 'muy',
    'if': 'si', 'then': 'entonces',
    'to': 'a', 'with': 'con', 'for': 'para', 'from': 'de', 'in': 'en', 'not': 'no',
}

QUESTION_WORDS = {'what', 'where', 'who', 'when', 'how', 'why'}
PRONOUNS = {'i': 'yo', 'you': 'tú', 'he': 'él', 'she': 'ella', 'we': 'nosotros', 'they': 'ellos'}
CONJUGATED_VERBS = {'am', 'is', 'are', 'have', 'has', 'want', 'wants', 'can'}
ARTICLES = {'the', 'a', 'an'}

EXCLUDED = {'dorothy', 'toto', 'kansas', 'oz', 'henry', 'em', 'scarecrow',
    'munchkin', 'munchkins', 'quadling', 'quadlings', 'winkie', 'winkies',
    'gillikin', 'gillikins', 'glinda', 'boq', 'nick', 'chopper', 'emerald', 'woodman', 'oh', 'ah'}

HOMOGRAPH_HANDLERS = {
    'like': {'verb_patterns': [r'\b(i|you|we|they|would|to|didn\'t|don\'t|does|do)\s+like\b',
        r'\blike\s+to\b', r'\blike\s+(it|him|her|them|this|that)\b'], 'comparison': 'como'},
    'back': {'return_patterns': [r'\bback\s+(to|into|through|from|home|again)\b',
        r'\b(go|going|went|come|came|get|got|bring|brought|take|took|turn|turned|gave|give)\s+back\b',
        r'\bback\s+and\s+forth\b'], 'body_part': 'espalda', 'return': 'de vuelta'},
    'left': {'direction_patterns': [r'\b(on|to|at|the)\s+left\b', r'\bleft\s+(hand|side|arm|leg|eye|foot)\b',
        r'\bturn(ed)?\s+left\b'], 'direction': 'izquierda', 'departed': 'se fue'},
    'right': {'direction_patterns': [r'\b(on|to|at|the)\s+right\b', r'\bright\s+(hand|side|arm|leg|eye|foot)\b',
        r'\bturn(ed)?\s+right\b'], 'correct_patterns': [r'\b(that\'s|you\'re|is|was|are|were|all)\s+right\b'],
        'direction': 'derecha', 'correct': 'correcto'},
    'little': {'quantity_patterns': [r'\ba\s+little\b(?!\s+(girl|boy|dog|house|man|woman|child|creature|thing|old|green))',
        r'\blittle\s+by\s+little\b', r'\blittle\s+while\b', r'\blittle\s+bit\b'],
        'size': 'pequeño', 'quantity': 'poco'},
}

HOMOGRAPH_WORDS = set(HOMOGRAPH_HANDLERS.keys())

# Load source
print("\nLoading source...")
with open('/mnt/project/WOZ_Source_20260114-1359z.txt', 'r') as f:
    source_text = f.read()

content_start = source_text.find('Dorothy lived')
story_text = source_text[content_start:]
tokens = re.findall(r"[A-Za-z']+|[^\w\s]|\s+", story_text)

words = [tok.lower() for tok in tokens if tok and tok[0].isalpha()]
total_words = len(words)
total_segments = (total_words + SEGMENT_SIZE - 1) // SEGMENT_SIZE
word_freq = Counter(words)

print(f"Total words: {total_words}")
print(f"Total segments: {total_segments}")

ALL_CONTENT = set(CONTENT_TRANSLATIONS.keys()) | set(PRETERITE.keys()) | set(PAST_TENSE_3RD_ONLY.keys()) | {'made', 'little'}

def is_intro_segment(seg):
    return (seg % SEGMENTS_PER_WAVE) < INTRO_SEGMENTS_PER_WAVE

segment_words = {}
for i, word in enumerate(words):
    seg = i // SEGMENT_SIZE
    if seg not in segment_words:
        segment_words[seg] = []
    segment_words[seg].append((word, i))

pass1_assignments = {}
used_words = set()
PASS2_ALL = set(PASS2_SCHEDULE.keys()) | set(PRONOUNS.keys()) | CONJUGATED_VERBS

for seg in range(total_segments):
    if not is_intro_segment(seg):
        continue
    candidates = [w for w, p in segment_words.get(seg, [])
                  if w in ALL_CONTENT and w not in used_words 
                  and w not in EXCLUDED and w not in PASS2_ALL]
    if candidates:
        best = max(set(candidates), key=lambda w: word_freq[w])
        pass1_assignments[best] = seg
        used_words.add(best)

print(f"Pass 1 assignments: {len(pass1_assignments)}")

def get_context(token_idx, window=50):
    start, end = max(0, token_idx - window), min(len(tokens), token_idx + window)
    return ' '.join(t for t in tokens[start:end] if t.strip())

def get_next_word(token_idx):
    for j in range(token_idx + 1, min(token_idx + 10, len(tokens))):
        if tokens[j] and tokens[j][0].isalpha():
            return tokens[j].lower()
    return None

def get_next_word_idx(token_idx):
    for j in range(token_idx + 1, min(token_idx + 10, len(tokens))):
        if tokens[j] and tokens[j][0].isalpha():
            return j
    return None

def get_next_n_words(token_idx, n):
    """Get the next n words as a list"""
    result = []
    j = token_idx + 1
    while j < len(tokens) and len(result) < n:
        if tokens[j] and tokens[j][0].isalpha():
            result.append(tokens[j].lower())
        j += 1
    return result

def get_prev_words_same_sentence(token_idx, count=5):
    prev, j = [], token_idx - 1
    while j >= 0 and len(prev) < count:
        tok = tokens[j]
        if tok in '.!?"': break
        if tok and tok[0].isalpha(): prev.insert(0, tok.lower())
        j -= 1
    return prev

def get_next_words(token_idx, count=3):
    nxt, j = [], token_idx + 1
    while j < len(tokens) and len(nxt) < count:
        if tokens[j] and tokens[j][0].isalpha(): nxt.append(tokens[j].lower())
        j += 1
    return nxt

def is_question_context(token_idx):
    for j in range(token_idx, min(token_idx + 40, len(tokens))):
        if tokens[j] == '?': return True
        if tokens[j] in '.!': return False
    return False

def resolve_question_word(word, token_idx):
    is_q = is_question_context(token_idx)
    return {'what': 'qué' if is_q else None, 'where': 'dónde' if is_q else 'donde',
            'who': 'quién' if is_q else 'quien', 'when': 'cuándo' if is_q else 'cuando',
            'how': 'cómo' if is_q else 'como', 'why': 'por qué' if is_q else 'porque'}.get(word)

def resolve_made(token_idx):
    nxt = get_next_word(token_idx)
    if nxt in ('of', 'from'): return 'hecho'
    if nxt == 'to': return 'hechos'
    subject = find_subject_for_verb(token_idx)
    return {'yo': 'hice', 'tú': 'hiciste', 'él': 'hizo', 'ella': 'hizo',
            'nosotros': 'hicimos', 'ellos': 'hicieron'}.get(subject, 'hizo')

def resolve_little(token_idx):
    ctx = get_context(token_idx).lower()
    for p in HOMOGRAPH_HANDLERS['little']['quantity_patterns']:
        if re.search(p, ctx): return 'poco'
    return 'pequeño'

def find_subject_for_verb(token_idx, check_forward_first=False):
    if check_forward_first:
        nxt = get_next_words(token_idx, 2)
        if nxt and nxt[0] in SUBJECT_MAP: return SUBJECT_MAP[nxt[0]]
        if nxt and nxt[0] in ('yo', 'tú', 'él', 'ella', 'nosotros', 'ellos'): return nxt[0]
        if nxt and nxt[0] in PLURAL_NOUN_SUBJECTS: return 'ellos'
    
    prev = get_prev_words_same_sentence(token_idx, 5)
    for w in reversed(prev):
        if w in SUBJECT_MAP: return SUBJECT_MAP[w]
        if w in ('yo', 'tú', 'él', 'ella', 'nosotros', 'ellos'): return w
        if w in PLURAL_NOUN_SUBJECTS: return 'ellos'
    
    if not check_forward_first:
        nxt = get_next_words(token_idx, 3)
        for w in nxt:
            if w in SUBJECT_MAP: return SUBJECT_MAP[w]
            if w in PLURAL_NOUN_SUBJECTS: return 'ellos'
    
    return 'él'

def needs_estar(token_idx):
    ctx = get_context(token_idx).lower()
    next_word = get_next_word(token_idx)
    if re.search(r'where\s+(am|is|are)\b', ctx): return True
    if next_word and next_word in ESTAR_TRIGGERS: return True
    return False

def conjugate_present(verb, token_idx):
    is_copula = verb in ('am', 'is', 'are')
    subject = find_subject_for_verb(token_idx, check_forward_first=is_copula)
    if verb in ('am', 'is', 'are'):
        inf = 'estar' if needs_estar(token_idx) else 'ser'
        return CONJUGATIONS[inf].get(subject, CONJUGATIONS[inf]['él'])
    elif verb in ('have', 'has'): return CONJUGATIONS['tener'].get(subject, 'tiene')
    elif verb in ('want', 'wants'): return CONJUGATIONS['querer'].get(subject, 'quiere')
    elif verb == 'can': return CONJUGATIONS['poder'].get(subject, 'puede')
    return None

def conjugate_preterite(verb, token_idx):
    if verb not in PRETERITE:
        subject = find_subject_for_verb(token_idx)
        if subject in ('él', 'ella', 'ellos'):
            return PAST_TENSE_3RD_ONLY.get(verb)
        return None
    subject = find_subject_for_verb(token_idx)
    return PRETERITE[verb].get(subject, PRETERITE[verb]['él'])

def resolve_homograph(word, token_idx):
    if word == 'little': return resolve_little(token_idx)
    if word not in HOMOGRAPH_HANDLERS: return None
    ctx = get_context(token_idx).lower()
    h = HOMOGRAPH_HANDLERS[word]
    if word == 'like':
        for p in h['verb_patterns']:
            if re.search(p, ctx): return None
        return h['comparison']
    elif word == 'back':
        for p in h['return_patterns']:
            if re.search(p, ctx): return h['return']
        return h['body_part']
    elif word == 'left':
        for p in h['direction_patterns']:
            if re.search(p, ctx): return h['direction']
        return h['departed']
    elif word == 'right':
        for p in h['direction_patterns']:
            if re.search(p, ctx): return h['direction']
        for p in h['correct_patterns']:
            if re.search(p, ctx): return h['correct']
        return h['direction']
    return None

def get_gender(spanish): return NOUN_GENDERS.get(spanish.lower(), 'm')

def get_article(spanish_noun, eng_article):
    g, is_plural = get_gender(spanish_noun), is_plural_spanish(spanish_noun)
    if eng_article.lower() in ('a', 'an'):
        return ('unas' if g == 'f' else 'unos') if is_plural else ('una' if g == 'f' else 'un')
    return ('las' if g == 'f' else 'los') if is_plural else ('la' if g == 'f' else 'el')

def apply_caps(spanish, original):
    if not original or not spanish: return spanish
    return spanish[0].upper() + spanish[1:] if original[0].isupper() else spanish

def is_pass1_active(word, segment): return word in pass1_assignments and segment >= pass1_assignments[word]
def is_pass2_active(word, segment): return word in PASS2_SCHEDULE and segment >= PASS2_SCHEDULE[word]

def is_phrasal_verb(word, token_idx):
    """Check if this word starts a phrasal verb - if so, don't translate it"""
    w = word.lower()
    if w not in PHRASAL_VERB_BASES:
        return False
    
    # Check if next word is a particle that forms phrasal verb
    next_w = get_next_word(token_idx)
    if next_w and next_w in PHRASAL_VERB_BASES[w]:
        return True
    return False

def is_protected_phrase_start(word, token_idx):
    """Check if this word starts a protected multi-word phrase.
    Returns the number of words in the phrase if found, 0 otherwise."""
    w = word.lower()
    if w not in PHRASE_STARTERS:
        return 0
    
    # Get next several words to check for phrase matches
    next_words = get_next_n_words(token_idx, 5)
    
    # Build candidate phrases of increasing length
    for phrase in ALL_PROTECTED_PHRASES:
        phrase_words = phrase.split()
        if phrase_words[0] != w:
            continue
        
        # Check if phrase matches
        if len(phrase_words) == 1:
            continue  # Single-word "phrases" handled elsewhere
        
        # Check remaining words
        matches = True
        for i, pw in enumerate(phrase_words[1:]):
            if i >= len(next_words) or next_words[i] != pw:
                matches = False
                break
        
        if matches:
            return len(phrase_words)
    
    return 0

def get_spanish(word, token_idx, segment):
    w = word.lower()
    
    # Check if this word starts a phrasal verb - if so, don't translate
    if is_phrasal_verb(w, token_idx):
        return None
    
    # Check if this word starts a protected phrase - if so, don't translate
    if is_protected_phrase_start(w, token_idx) > 0:
        return None
    
    if w in PRONOUNS and is_pass2_active(w, segment): return PRONOUNS[w]
    if w in CONJUGATED_VERBS and is_pass2_active(w, segment): return conjugate_present(w, token_idx)
    if w in QUESTION_WORDS and is_pass2_active(w, segment): return resolve_question_word(w, token_idx)
    if w in PASS2_SIMPLE and is_pass2_active(w, segment): return PASS2_SIMPLE[w]
    if is_pass1_active(w, segment):
        if w in HOMOGRAPH_WORDS: return resolve_homograph(w, token_idx)
        if w == 'made': return resolve_made(token_idx)
        if w in PRETERITE or w in PAST_TENSE_3RD_ONLY: return conjugate_preterite(w, token_idx)
        if w in CONTENT_TRANSLATIONS: return CONTENT_TRANSLATIONS[w]
    return None

def would_stack_prepositions(token_idx):
    nxt = get_next_word(token_idx)
    if nxt in ('a', 'an'):
        return True
    return False

def check_to_before_infinitive(token_idx, segment):
    """Check if this 'to' precedes a verb that will translate to Spanish infinitive.
    Returns the next word index if we should suppress 'to', else None."""
    next_idx = get_next_word_idx(token_idx)
    if next_idx is None:
        return None
    
    next_word = tokens[next_idx].lower()
    
    # Check if the next word is an English verb that translates to Spanish infinitive
    if next_word in ENGLISH_VERBS_TO_INFINITIVES:
        # Check if that verb is active (will be translated)
        next_seg = segment  # Same segment approximation
        if is_pass1_active(next_word, next_seg):
            # But also check it's not part of a phrasal verb!
            if not is_phrasal_verb(next_word, next_idx):
                return next_idx
    
    return None

# Check if adjective followed by noun that will both be Spanish
def check_adj_noun_swap(token_idx, word, segment):
    """Returns (should_swap, noun_idx, noun_word, noun_spanish) if adj+noun should swap"""
    w = word.lower()
    if w not in ENGLISH_ADJECTIVES:
        return (False, None, None, None)
    
    next_idx = get_next_word_idx(token_idx)
    if next_idx is None:
        return (False, None, None, None)
    
    next_word = tokens[next_idx].lower()
    if next_word not in ENGLISH_NOUNS:
        return (False, None, None, None)
    
    # Check if both will be Spanish in this segment
    next_seg = segment  # Assume same segment for simplicity
    adj_spanish = get_spanish(w, token_idx, segment)
    noun_spanish = get_spanish(next_word, next_idx, next_seg)
    
    if adj_spanish and noun_spanish:
        return (True, next_idx, next_word, noun_spanish)
    
    return (False, None, None, None)

# Process
print("\nProcessing...")
encounter_count, last_seen, output = {}, {}, []
stats = {'pass1_first': 0, 'pass2_first': 0, 'glossed': 0, 'unglossed': 0,
         'articles_bound': 0, 'prepositions_bound': 0, 'to_skipped': 0,
         'adj_noun_swaps': 0, 'adjacent_gloss_suppressed': 0,
         'to_before_infinitive_suppressed': 0, 'protected_phrases': 0,
         'del_contractions': 0}

def should_gloss(word, position):
    count = encounter_count.get(word, 0)
    if count < GLOSS_ENCOUNTERS: return True
    if word in last_seen and (position - last_seen[word]) > RE_GLOSS_GAP: return True
    return False

# Track last output for adjacent gloss suppression
last_was_glossed = False
skip_next_token_idx = set()  # Tokens to skip (already processed in swap or phrase)

i, word_position = 0, 0
while i < len(tokens):
    tok = tokens[i]
    
    # Skip tokens already processed in a swap or protected phrase
    if i in skip_next_token_idx:
        i += 1
        continue
    
    if not tok or not tok[0].isalpha():
        output.append(tok)
        i += 1
        continue
    
    word = tok.lower()
    current_segment = word_position // SEGMENT_SIZE
    
    if word in EXCLUDED:
        output.append(tok)
        word_position += 1
        i += 1
        last_was_glossed = False
        continue
    
    # Check if this starts a protected phrase - if so, output whole phrase in English
    phrase_len = is_protected_phrase_start(word, i)
    if phrase_len > 0:
        # Output this word and mark subsequent words in phrase to skip
        output.append(tok)
        word_position += 1
        
        # Mark the rest of the phrase words to be skipped (they'll be output as-is)
        words_found = 0
        j = i + 1
        while j < len(tokens) and words_found < phrase_len - 1:
            if tokens[j] and tokens[j][0].isalpha():
                words_found += 1
            j += 1
        
        # Don't skip - let them be processed normally as English
        stats['protected_phrases'] += 1
        i += 1
        last_was_glossed = False
        continue
    
    # Check if this is "to" before an infinitive verb
    if word == 'to':
        inf_check = check_to_before_infinitive(i, current_segment)
        if inf_check is not None:
            # Suppress the "to" - don't output it, don't increment word_position
            stats['to_before_infinitive_suppressed'] += 1
            i += 1
            continue
    
    # Special handling for "to" - don't translate if it would create "a a"
    if word == 'to' and is_pass2_active('to', current_segment):
        if would_stack_prepositions(i):
            output.append(tok)
            stats['to_skipped'] += 1
            word_position += 1
            i += 1
            last_was_glossed = False
            continue
    
    # Article binding
    if word in ARTICLES:
        next_i = i + 1
        while next_i < len(tokens) and tokens[next_i] and not tokens[next_i][0].isalpha():
            next_i += 1
        if next_i < len(tokens):
            next_word = tokens[next_i].lower()
            next_seg = (word_position + 1) // SEGMENT_SIZE
            next_spanish = get_spanish(next_word, next_i, next_seg)
            if next_spanish and next_word not in HOMOGRAPH_WORDS and next_word != 'made':
                if next_spanish.lower() not in SPANISH_ADJECTIVES:
                    spanish_art = apply_caps(get_article(next_spanish, word), tok)
                    next_needs_gloss = should_gloss(next_word, word_position + 1) and not last_was_glossed
                    output.append(f"{spanish_art}{{{tok}}}" if next_needs_gloss else spanish_art)
                    stats['articles_bound'] += 1
                    word_position += 1
                    i += 1
                    last_was_glossed = next_needs_gloss
                    continue
        output.append(tok)
        word_position += 1
        i += 1
        last_was_glossed = False
        continue
    
    # Parasitic preposition binding
    if word in PARASITIC_PREPOSITIONS and word not in PASS2_SCHEDULE:
        # Check if this is part of a phrasal verb (don't translate preposition)
        prev_words = get_prev_words_same_sentence(i, 2)
        is_phrasal = False
        for prev_w in prev_words:
            if prev_w in PHRASAL_VERB_BASES and word in PHRASAL_VERB_BASES.get(prev_w, set()):
                is_phrasal = True
                break
        
        if is_phrasal:
            # Keep preposition as English - it's part of a phrasal verb
            output.append(tok)
            word_position += 1
            i += 1
            last_was_glossed = False
            continue
        
        next_i = i + 1
        while next_i < len(tokens) and tokens[next_i] and not tokens[next_i][0].isalpha():
            next_i += 1
        if next_i < len(tokens):
            next_word = tokens[next_i].lower()
            next_seg = (word_position + 1) // SEGMENT_SIZE
            next_spanish = get_spanish(next_word, next_i, next_seg)
            if next_spanish:
                spanish_prep = apply_caps(PARASITIC_PREPOSITIONS[word], tok)
                next_needs_gloss = should_gloss(next_word, word_position + 1) and not last_was_glossed
                output.append(f"{spanish_prep}{{{tok}}}" if next_needs_gloss else spanish_prep)
                stats['prepositions_bound'] += 1
                word_position += 1
                i += 1
                last_was_glossed = next_needs_gloss
                continue
        output.append(tok)
        word_position += 1
        i += 1
        last_was_glossed = False
        continue
    
    # Check for adjective-noun swap
    should_swap, noun_idx, noun_word, noun_spanish = check_adj_noun_swap(i, word, current_segment)
    
    if should_swap:
        # Get Spanish for adjective
        adj_spanish = get_spanish(word, i, current_segment)
        # Apply gender agreement
        adj_spanish = feminize_adjective(adj_spanish, noun_spanish)
        adj_spanish = apply_caps(adj_spanish, tok)
        noun_spanish_capped = apply_caps(noun_spanish, tokens[noun_idx])
        
        # Track encounters
        if word not in encounter_count: encounter_count[word] = 0
        encounter_count[word] += 1
        if noun_word not in encounter_count: encounter_count[noun_word] = 0
        encounter_count[noun_word] += 1
        
        adj_is_first = encounter_count[word] == 1
        noun_is_first = encounter_count[noun_word] == 1
        
        # Determine glossing - only gloss first word if last wasn't glossed
        adj_needs_gloss = should_gloss(word, word_position) and not last_was_glossed
        noun_needs_gloss = should_gloss(noun_word, word_position + 1) and not adj_needs_gloss
        
        last_seen[word] = word_position
        last_seen[noun_word] = word_position + 1
        
        # Output: NOUN then ADJECTIVE (Spanish word order)
        # Collect whitespace/punctuation between adj and noun
        between = []
        for j in range(i + 1, noun_idx):
            between.append(tokens[j])
        
        # First occurrence markers (no bold, just use plain format)
        noun_marker = '*' if noun_is_first else ''
        adj_marker = '*' if adj_is_first else ''
        
        if noun_is_first:
            stats['pass1_first'] += 1
        if adj_is_first:
            stats['pass1_first'] += 1
        
        # Output noun first, then adjective
        if noun_needs_gloss:
            output.append(f"{noun_marker}{noun_spanish_capped}{noun_marker}{{{tokens[noun_idx]}}}")
            stats['glossed'] += 1
        else:
            output.append(f"{noun_marker}{noun_spanish_capped}{noun_marker}" if noun_is_first else noun_spanish_capped)
            if not noun_is_first: stats['unglossed'] += 1
        
        # Add whitespace
        output.append(' ')
        
        if adj_needs_gloss:
            output.append(f"{adj_marker}{adj_spanish}{adj_marker}{{{tok}}}")
            stats['glossed'] += 1
        else:
            output.append(f"{adj_marker}{adj_spanish}{adj_marker}" if adj_is_first else adj_spanish)
            if not adj_is_first: stats['unglossed'] += 1
        
        stats['adj_noun_swaps'] += 1
        skip_next_token_idx.add(noun_idx)
        
        # Skip whitespace between adj and noun
        for j in range(i + 1, noun_idx):
            skip_next_token_idx.add(j)
        
        word_position += 2
        i += 1
        last_was_glossed = adj_needs_gloss or noun_needs_gloss
        continue
    
    # Regular word processing
    spanish = get_spanish(word, i, current_segment)
    if spanish:
        if word not in encounter_count: encounter_count[word] = 0
        encounter_count[word] += 1
        count = encounter_count[word]
        spanish = apply_caps(spanish, tok)
        
        # Suppress gloss if last was glossed
        needs_gloss = should_gloss(word, word_position)
        if last_was_glossed and needs_gloss:
            needs_gloss = False
            stats['adjacent_gloss_suppressed'] += 1
        
        last_seen[word] = word_position
        is_pass2 = word in PASS2_SCHEDULE or word in PRONOUNS or word in CONJUGATED_VERBS
        
        if count == 1:
            stats['pass2_first' if is_pass2 else 'pass1_first'] += 1
            # No bold for first occurrence - just use * markers
            output.append(f"*{spanish}*{{{tok}}}" if needs_gloss else f"*{spanish}*")
            last_was_glossed = needs_gloss
        elif needs_gloss:
            output.append(f"{spanish}{{{tok}}}")
            stats['glossed'] += 1
            last_was_glossed = True
        else:
            output.append(spanish)
            stats['unglossed'] += 1
            last_was_glossed = False
        
        word_position += 1
        i += 1
        continue
    
    output.append(tok)
    word_position += 1
    i += 1
    last_was_glossed = False

# Post-process: de + el → del
result = ''.join(output)
del_count = [0]
def contract_del(m):
    del_count[0] += 1
    return 'Del' if m.group(1)[0].isupper() else 'del'
result = re.sub(r'\b(de|De)\s+el\b(?!\{)', contract_del, result)
stats['del_contractions'] = del_count[0]

# Post-process: fix "en a the" and "A be" idioms
result = re.sub(r'\ben a the\b', 'en the', result, flags=re.I)
result = re.sub(r'\bA be sure\b', 'To be sure', result)
result = re.sub(r'\bA be\b', 'To be', result)

final = source_text[:content_start] + result
timestamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%Mz')
outfile = f'/home/claude/WOZ_SBL_v20_{timestamp}.txt'
with open(outfile, 'w') as f: f.write(final)

print(f"\nSaved: {outfile}")
print(f"\n--- STATISTICS ---")
for k, v in stats.items(): print(f"  {k}: {v}")

# Validation
print("\n" + "=" * 70)
print("VALIDATION")
print("=" * 70)

# Check for adjacent glossed words
adjacent_gloss = len(re.findall(r'[a-záéíóúñü]+\{[^}]+\}\s+[a-záéíóúñü]+\{[^}]+\}', result))
print(f"\nAdjacent glossed words: {adjacent_gloss}")

# Check for "to + infinitive" patterns
to_inf_count = 0
for inf in ENGLISH_VERBS_TO_INFINITIVES.values():
    to_inf_count += len(re.findall(rf'\bto\s+{inf}\b', result, re.I))
    to_inf_count += len(re.findall(rf'\bto\s+\*{inf}\*', result, re.I))
print(f"Remaining 'to + infinitive' patterns: {to_inf_count}")

# Check word order samples
print("\nWord order samples (should show noun-adj order):")
for pattern in ['niña pequeña', 'pequeña niña']:
    count = len(re.findall(pattern, result, re.I))
    if count > 0:
        print(f"  '{pattern}': {count}")

# Check protected phrases
print("\nProtected phrase samples:")
for phrase in ['of course', 'at once', 'Good gracious']:
    count = len(re.findall(phrase, result, re.I))
    if count > 0:
        print(f"  '{phrase}': {count}")

print("\n" + "=" * 70)
print("COMPLETE")
print("=" * 70)
