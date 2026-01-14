-- StoryBridge Learning Database Schema v1.0
-- Consolidates all lookup data for the SBL processor

-- ============================================
-- PROTECTED PHRASES
-- Phrases that should not be partially translated
-- ============================================

CREATE TABLE IF NOT EXISTS protected_phrases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phrase TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,  -- 'phrasal_verb', 'fixed_expression', 'exclamation', 'greeting', 'book_specific'
    book TEXT DEFAULT 'all', -- 'all', 'woz', 'heidi', etc.
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Phrasal verbs (verb + particle combinations)
CREATE TABLE IF NOT EXISTS phrasal_verbs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    verb TEXT NOT NULL,
    particle TEXT NOT NULL,
    notes TEXT,
    UNIQUE(verb, particle)
);

-- ============================================
-- VOCABULARY
-- Content words and their Spanish translations
-- ============================================

CREATE TABLE IF NOT EXISTS vocabulary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    english TEXT NOT NULL,
    spanish TEXT NOT NULL,
    pos TEXT,  -- 'noun', 'verb', 'adjective', 'adverb', etc.
    gender TEXT,  -- 'm', 'f', or NULL for non-nouns
    is_plural INTEGER DEFAULT 0,
    notes TEXT,
    UNIQUE(english, spanish)
);

-- ============================================
-- VERB CONJUGATIONS
-- Spanish verb forms
-- ============================================

CREATE TABLE IF NOT EXISTS verb_conjugations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    infinitive TEXT NOT NULL,
    infinitive_english TEXT,
    tense TEXT NOT NULL,  -- 'present', 'preterite', 'imperfect', etc.
    person TEXT NOT NULL, -- 'yo', 'tú', 'él', 'nosotros', 'ellos'
    form TEXT NOT NULL,
    UNIQUE(infinitive, tense, person)
);

-- English past tense to Spanish mapping
CREATE TABLE IF NOT EXISTS english_past_tense (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    english TEXT NOT NULL UNIQUE,
    infinitive_spanish TEXT NOT NULL,
    third_person_only INTEGER DEFAULT 0,  -- 1 if we only have 3rd person form
    notes TEXT
);

-- ============================================
-- HOMOGRAPHS
-- Words with multiple meanings requiring context
-- ============================================

CREATE TABLE IF NOT EXISTS homographs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    english TEXT NOT NULL,
    meaning_type TEXT NOT NULL,  -- 'direction', 'body_part', 'verb', 'comparison', etc.
    spanish TEXT NOT NULL,
    pattern TEXT,  -- regex pattern to detect this meaning
    priority INTEGER DEFAULT 0,  -- higher = check first
    UNIQUE(english, meaning_type)
);

-- ============================================
-- EXCLUDED WORDS
-- Words that should never be translated
-- ============================================

CREATE TABLE IF NOT EXISTS excluded_words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    category TEXT,  -- 'character', 'place', 'title', 'interjection'
    book TEXT DEFAULT 'all',
    UNIQUE(word, book)
);

-- ============================================
-- FUNCTION WORDS
-- Pass 2 schedule (pronouns, prepositions, etc.)
-- ============================================

CREATE TABLE IF NOT EXISTS function_words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    english TEXT NOT NULL UNIQUE,
    spanish TEXT NOT NULL,
    word_type TEXT,  -- 'pronoun', 'preposition', 'conjunction', 'question', 'verb'
    activation_segment INTEGER NOT NULL  -- when this word activates
);

-- ============================================
-- GENDERED ADJECTIVES
-- Adjective masculine/feminine pairs
-- ============================================

CREATE TABLE IF NOT EXISTS gendered_adjectives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    masculine TEXT NOT NULL UNIQUE,
    feminine TEXT NOT NULL
);

-- ============================================
-- SUBJECT MAPPING
-- English subjects to Spanish pronouns
-- ============================================

CREATE TABLE IF NOT EXISTS subject_mapping (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    english TEXT NOT NULL UNIQUE,
    spanish_pronoun TEXT NOT NULL
);

-- ============================================
-- ESTAR TRIGGERS
-- Words that trigger estar instead of ser
-- ============================================

CREATE TABLE IF NOT EXISTS estar_triggers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL UNIQUE
);

-- ============================================
-- INDEXES for performance
-- ============================================

CREATE INDEX IF NOT EXISTS idx_vocabulary_english ON vocabulary(english);
CREATE INDEX IF NOT EXISTS idx_phrasal_verbs_verb ON phrasal_verbs(verb);
CREATE INDEX IF NOT EXISTS idx_protected_phrases_category ON protected_phrases(category);
CREATE INDEX IF NOT EXISTS idx_homographs_english ON homographs(english);
CREATE INDEX IF NOT EXISTS idx_verb_conjugations_infinitive ON verb_conjugations(infinitive);
CREATE INDEX IF NOT EXISTS idx_english_past_tense_english ON english_past_tense(english);

