"""Find the most similar profiles of every profile with cosine similarity."""
import time

from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

from aggregator.ml.features import fit_vectors
from aggregator.ml.preprocess import preprocess
from aggregator.ml.read_profiles import get_spark, read_profiles, write_table

# How many similar profiles we keep for each profile
TOP_N = 10

# How many of the heaviest words of each profile take part in the comparison
TOP_WORDS = 20

# Turns every vector into rows: one row for each (profile, word, weight)
def word_rows(vectors: DataFrame) -> DataFrame:
    to_list = F.udf(
        lambda v: [(int(i), float(w)) for i, w in zip(v.indices, v.values)],
        "array<struct<word:int,weight:double>>",
    )
    exploded = vectors.select("id", F.explode(to_list("vector")).alias("item"))
    return exploded.select("id", "item.word", "item.weight")

# Keeps only the TOP_WORDS heaviest words of every profile
def keep_heavy_words(rows: DataFrame) -> DataFrame:
    heaviest_first = Window.partitionBy("id").orderBy(F.desc("weight"))
    ranked = rows.withColumn("rank", F.row_number().over(heaviest_first))
    return ranked.filter(F.col("rank") <= TOP_WORDS).drop("rank")

# Cosine similarity: join on common words, multiply the weights, add them up
def cosine_similarity(rows: DataFrame) -> DataFrame:
    a = rows.toDF("profile_id", "word", "weight_a")
    b = rows.toDF("similar_id", "word", "weight_b")
    pairs = a.join(b, "word").filter(F.col("profile_id") != F.col("similar_id"))
    return pairs.groupBy("profile_id", "similar_id").agg(
        F.sum(F.col("weight_a") * F.col("weight_b")).alias("score")
    )

# Keeps only the TOP_N most similar profiles of every profile
def keep_top(scores: DataFrame) -> DataFrame:
    best_first = Window.partitionBy("profile_id").orderBy(F.desc("score"))
    ranked = scores.withColumn("rank", F.row_number().over(best_first))
    return ranked.filter(F.col("rank") <= TOP_N).drop("rank")

# All the steps together: from vectors to the most similar profiles
def find_similar(vectors: DataFrame) -> DataFrame:
    rows = keep_heavy_words(word_rows(vectors))
    return keep_top(cosine_similarity(rows))

if __name__ == "__main__":
    spark = get_spark()
    # More and smaller pieces, so that each one fits in memory
    spark.conf.set("spark.sql.shuffle.partitions", 400)
    # Stop Spark from merging the small pieces back into a few big ones
    spark.conf.set("spark.sql.adaptive.coalescePartitions.enabled", "false")

    words = preprocess(read_profiles(spark)).cache()
    vectors = fit_vectors(words).transform(words).select("id", "vector")

    started = time.time()
    similar = find_similar(vectors).cache()
    print("Pairs:", similar.count(), "Seconds:", round(time.time() - started))

    write_table(similar, "similar_profiles")
    print("Saved to similar_profiles")

    spark.stop()