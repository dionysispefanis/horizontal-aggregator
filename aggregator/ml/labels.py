"""Turn the heaviest words of a cluster into a readable name."""

# Abbreviations that appear in the cluster names; they are written in capitals
ABBREVIATIONS = {"ai", "api", "asp", "aws", "b2b", "c#", "c++", "css", "html", "ios", "js", "llm", "net", "php", "sql"}

# Picks the first n words of a list, skipping words that are almost the same
# as a word already picked (agent after agents, engineers after engineer)
def pick_words(top: list, n: int) -> list:
    chosen = []
    for word in top:
        similar = any(word.startswith(c) or c.startswith(word) for c in chosen)
        if not similar:
            chosen.append(word)
        if len(chosen) == n:
            break
    return chosen

# Makes a word look nice in a name: AI, SQL, CSS in capitals, the others with a capital first letter
def nice_word(word: str) -> str:
    if word in ABBREVIATIONS:
        return word.upper()
    return word.capitalize()

# Builds the name of a cluster from its heaviest words, e.g. "Energy, Renewable, Hydrogen"
def make_label(top: list, n: int) -> str:
    return ", ".join(nice_word(word) for word in pick_words(top, n))