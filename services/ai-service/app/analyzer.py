import re
from collections import Counter

STOP = {"the", "is", "a", "i", "to", "in", "it"}

def normalize_text(text):
    return re.sub(r'\s+',' ',text).strip()

def count_characters(text):
    return len(text)

def count_words(text):
    return len(text.split())

def words(text):
    return re.findall(r'[a-zA-Z]+',text)

def avg_word_length(text):
    all_words = words(text)
    if not all_words:
        return 0.0
    return sum(len(w) for w in all_words) / len(all_words)
def keywords(text):
    all_words = [w for w in words(text) if w not in STOP]
    return Counter(all_words).most_common(5)

#+ is the "one or more" quantifier in regex. It makes the character class greedily consume all consecutive sentence-ending characters as a single match.
#[...] is a character class — it matches one character from the set inside. So [.!?] means "match a ., a !, or a ?".
def count_sentences(text):
    return len(re.findall(r'[.!?]+',text))

type analyze_result = dict[str,str|int|float|list]

def analyze_document(text:str)->analyze_result:
    character_count = count_characters(text)
    word_count = count_words(text)
    sentence_count = count_sentences(text)
    average_word_length = avg_word_length(text)
    all_keywords = keywords(text)
    
    return {
        'character_count' : character_count,
        'word_count' : word_count,
        "sentence_count" : sentence_count,
        'average_word_length': average_word_length,
        'keywords' : all_keywords
    }