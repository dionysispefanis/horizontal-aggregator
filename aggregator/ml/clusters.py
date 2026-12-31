"""Group the profiles into clusters with KMeans and save them to the database."""
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import ClusteringEvaluator
from pyspark.sql import functions as F

from aggregator.ml.features import fit_vectors
from aggregator.ml.labels import make_label
from aggregator.ml.preprocess import preprocess
from aggregator.ml.read_profiles import get_spark, read_profiles, write_table

# Number of clusters, chosen on 31/12 from the silhouette and the words of k = 10, 20, 30, 40
K = 20

# How many of the heaviest words make the name of a cluster
LABEL_WORDS = 3

# Groups the vectors into k clusters, with the same distance as cosine similarity
def fit_clusters(vectors, k: int):
    kmeans = KMeans(
        k=k, featuresCol="vector", predictionCol="cluster",
        distanceMeasure="cosine", seed=1,
    )
    return kmeans.fit(vectors)

# Returns the n heaviest words of every cluster center
def cluster_words(model, vocabulary: list, n: int = 6) -> list:
    result = []
    for center in model.clusterCenters():
        heaviest = center.argsort()[::-1][:n]
        result.append([vocabulary[i] for i in heaviest])
    return result

# Names every cluster with its heaviest words, e.g. "Energy, Renewable, Hydrogen"
def cluster_labels(spark, model, vocabulary: list):
    rows = []
    for number, top in enumerate(cluster_words(model, vocabulary, 10)):
        rows.append((number, make_label(top, LABEL_WORDS)))
    return spark.createDataFrame(rows, "cluster int, label string")

if __name__ == "__main__":
    spark = get_spark()
    words = preprocess(read_profiles(spark)).cache()
    tfidf = fit_vectors(words)
    vocabulary = tfidf.stages[0].vocabulary
    vectors = tfidf.transform(words).select("id", "vector").cache()

    model = fit_clusters(vectors, K)
    clusters = model.transform(vectors)

    # Silhouette: near 1 clear clusters, near 0 profiles on the border
    evaluator = ClusteringEvaluator(
        featuresCol="vector", predictionCol="cluster", distanceMeasure="cosine"
    )
    print(f"k={K}: silhouette {evaluator.evaluate(clusters):.3f}")

    # One row for every profile: its cluster and the name of the cluster
    labels = cluster_labels(spark, model, vocabulary)
    assignments = clusters.join(labels, "cluster").select(
        F.col("id").alias("profile_id"), F.col("cluster").alias("cluster_id"), "label"
    )
    assignments.groupBy("cluster_id", "label").count().orderBy("cluster_id").show(K, truncate=False)

    write_table(assignments, "cluster_assignments")
    print("Saved to cluster_assignments")

    spark.stop()