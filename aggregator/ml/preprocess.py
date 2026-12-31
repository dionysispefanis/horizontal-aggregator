"""Turn each profile into a clean list of words."""
from pyspark.ml.feature import RegexTokenizer, StopWordsRemover
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

from aggregator.ml.read_profiles import get_spark, read_profiles

# Terms written as two words that mean one thing: "front-end" -> "frontend"
FRONT_BACK_END = r"(?i)\b(front|back)[\s-]?end\b"
FULL_STACK = r"(?i)\bfull[\s-]?stack\b"

# Split on anything that is not a letter, a digit, "+" or "#"
SPLIT_PATTERN = r"[^\p{L}\p{N}+#]+"

# Profiles with fewer words than this are too short to compare
MIN_WORDS = 30

# Words with no topic in our sources: parts of the HN post template
EXTRA_STOPWORDS = ["yes", "willing", "relocate", "re", "ve", "ll", "d", "m", "using", "full"]

# Joins the three text fields of a profile into one column
def add_text(profiles: DataFrame) -> DataFrame:
    text = F.concat_ws(" ", "description", "services", "skills")
    text = F.regexp_replace(text, FRONT_BACK_END, "$1end")
    text = F.regexp_replace(text, FULL_STACK, "fullstack")
    return profiles.select("id", "source", text.alias("text"))


# Splits the text into lowercase words and removes common English words
def add_words(df: DataFrame) -> DataFrame:
    tokenizer = RegexTokenizer(inputCol="text", outputCol="tokens", pattern=SPLIT_PATTERN)
    stop_words = StopWordsRemover.loadDefaultStopWords("english") + EXTRA_STOPWORDS
    remover = StopWordsRemover(inputCol="tokens", outputCol="words", stopWords=stop_words)
    return remover.transform(tokenizer.transform(df))


# Full preprocessing: keeps only the profiles with enough text to compare
def preprocess(profiles: DataFrame) -> DataFrame:
    df = add_words(add_text(profiles))
    return df.filter(F.size("tokens") >= MIN_WORDS).select("id", "source", "words")


if __name__ == "__main__":
    spark = get_spark()
    df = preprocess(read_profiles(spark))
    print("Profiles for ML:", df.count())
    spark.stop()