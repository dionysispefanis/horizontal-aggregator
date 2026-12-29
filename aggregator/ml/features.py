"""Turn the words of each profile into a TF-IDF vector."""

from pyspark.ml import Pipeline, PipelineModel
from pyspark.ml.feature import IDF, CountVectorizer, Normalizer
from pyspark.sql import DataFrame

from aggregator.ml.preprocess import preprocess
from aggregator.ml.read_profiles import get_spark, read_profiles

# Keep at most this many words, the most frequent ones
VOCAB_SIZE = 50_000

# A word counts only if at least this many profiles use it
MIN_PROFILES = 5

# Learns the vocabulary and the word weights from all profiles - tf idf
def fit_vectors(words: DataFrame) -> PipelineModel:
    counter = CountVectorizer(
        inputCol="words", outputCol="tf", vocabSize=VOCAB_SIZE, minDF=MIN_PROFILES
    )
    idf = IDF(inputCol="tf", outputCol="tfidf")
    normalizer = Normalizer(inputCol="tfidf", outputCol="vector", p=2.0)
    return Pipeline(stages=[counter, idf, normalizer]).fit(words)

# Returns the n words with the biggest weight in one vector
def top_words(vector, vocabulary: list, n: int = 8) -> list:
    pairs = sorted(zip(vector.indices, vector.values), key=lambda pair: -pair[1])
    return [(vocabulary[i], round(float(weight), 2)) for i, weight in pairs[:n]]


if __name__ == "__main__":
    spark = get_spark()
    profiles = read_profiles(spark)
    words = preprocess(profiles).cache()

    model = fit_vectors(words)
    vocabulary = model.stages[0].vocabulary
    print("Vocabulary size:", len(vocabulary))

    # Check the result in 3 CORDIS companies
    sample = words.filter(words.source == "cordis").limit(3)
    names = profiles.select("id", "name")
    for row in model.transform(sample).join(names, "id").collect():
        print(row.name, top_words(row.vector, vocabulary))
    spark.stop()