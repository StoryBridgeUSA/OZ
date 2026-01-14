# StoryBridge OZ Repository

StoryBridge Spanish Learning Edition of "The Wonderful Wizard of Oz"

## Files

| File | Description |
|------|-------------|
| `storybridge.db` | SQLite database with all lookup tables |
| `sbl_database_schema.sql` | Database schema definition |
| `create_storybridge_db.py` | Script to recreate/populate database |
| `sbl_processor_v20.py` | Current processor (v20) |
| `WOZ_Source_20260114-1359z.txt` | Clean source text |

## Database Tables

- `phrasal_verbs` - verb + particle pairs (put on, take off)
- `protected_phrases` - Fixed expressions, idioms, exclamations
- `vocabulary` - Content words with POS, gender, plural flags
- `gendered_adjectives` - masculine/feminine pairs
- `function_words` - Pass 2 schedule with activation segments
- `excluded_words` - Characters, places, never-translate words
- `homographs` - Context-dependent translations
- `subject_mapping` - English → Spanish pronoun
- `estar_triggers` - Words that trigger estar vs ser
- `english_past_tense` - Past tense → Spanish infinitive

## Contact

StoryBridge, LLC  
Website: StoryBridgeUSA.com  
Email: Learning@StoryBridgeUSA.com
