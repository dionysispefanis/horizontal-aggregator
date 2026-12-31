"""Group the profiles into clusters with KMeans"""
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import ClusteringEvaluator

from aggregator.ml.features import fit_vectors
from aggregator.ml.preprocess import preprocess
from aggregator.ml.read_profiles import get_spark, read_profiles


# The numbers of clusters we try
K_VALUES = (10, 20, 30, 40)

# For this number of clusters we also print the words and the sources
SHOW_K = 20

# Groups the vectors into k clusters, with the same distance as cosine similarity
def fit_clusters(vectors, k: int):
    kmeans = KMeans(
        k=k, featuresCol="vector", predictionCol="cluster", distanceMeasure="cosine",
        seed=1
    )
    return kmeans.fit(vectors)

# Returns the n heaviest words of every cluster center
def cluster_words(model, vocabulary: list, n: int = 6) -> list:
    result = []
    for center in model.clusterCenters():
        heaviest = center.argsort()[::-1][:n]
        result.append([vocabulary[i] for i in heaviest])
    return result

if __name__ == "__main__":
    spark = get_spark()
    words = preprocess(read_profiles(spark)).cache()
    tfidf = fit_vectors(words)
    vocabulary = tfidf.stages[0].vocabulary
    vectors = tfidf.transform(words).select("id", "source", "vector").cache()

    evaluator = ClusteringEvaluator(
        featuresCol="vector", predictionCol="cluster", distanceMeasure="cosine"
    )

    for k in K_VALUES:
        model = fit_clusters(vectors, k)
        clusters = model.transform(vectors)
        print(f"k={k}: silhouette {evaluator.evaluate(clusters):.3f}")

        if k == SHOW_K:
            for number, top in enumerate(cluster_words(model, vocabulary)):
                print(number, top)
            # How many profiles of each source are in every cluster
            clusters.groupBy("cluster").pivot("source").count().orderBy("cluster").show(SHOW_K)

    spark.stop()