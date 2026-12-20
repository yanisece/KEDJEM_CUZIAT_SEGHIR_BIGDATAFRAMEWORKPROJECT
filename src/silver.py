"""Silver: bronze CSV on S3 -> typed and cleaned Iceberg tables, registered in Polaris.

    source src/env.sh
    spark-submit --packages $ICEBERG_PACKAGE src/silver.py

Writes polaris.football_silver.{matches, shootouts, rejected} with createOrReplace: a rerun rebuilds them.
"""

import os
import time

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

BUCKET = os.environ["LAB_BUCKET_NAME"]
BRONZE = f"s3a://{BUCKET}/{os.environ['BRONZE_PREFIX']}"
KEY = ["match_date", "home_team", "away_team"]

spark = (
    SparkSession.builder.appName("football-silver")
    .master("local[*]")
    .config("spark.hadoop.fs.s3a.endpoint", os.environ["S3_ENDPOINT_URL"])
    .config("spark.hadoop.fs.s3a.access.key", os.environ["AWS_ACCESS_KEY_ID"])
    .config("spark.hadoop.fs.s3a.secret.key", os.environ["AWS_SECRET_ACCESS_KEY"])
    .config("spark.hadoop.fs.s3a.session.token", os.environ.get("AWS_SESSION_TOKEN", ""))
    .config("spark.hadoop.fs.s3a.endpoint.region", os.environ["AWS_REGION"])
    .config("spark.hadoop.fs.s3a.aws.credentials.provider",
            "org.apache.hadoop.fs.s3a.TemporaryAWSCredentialsProvider")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.polaris", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.polaris.type", "rest")
    .config("spark.sql.catalog.polaris.uri", f"{os.environ['POLARIS_URI']}/api/catalog")
    .config("spark.sql.catalog.polaris.warehouse", os.environ["POLARIS_CATALOG"])
    .config("spark.sql.catalog.polaris.credential", os.environ["POLARIS_DEV_CREDENTIAL"])
    .config("spark.sql.catalog.polaris.scope", "PRINCIPAL_ROLE:ALL")
    # No credential vending on this storage: Iceberg files are written with the S3A keys above
    .config("spark.sql.catalog.polaris.io-impl", "org.apache.iceberg.hadoop.HadoopFileIO")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")
start = time.time()


def bronze(name):
    # Everything read as string: typing is done below, so that a bad value is counted instead of failing the job
    return spark.read.option("header", True).csv(f"{BRONZE}/{name}.csv")


def reject(df, source, reason):
    return df.select(F.lit(source).alias("source"), F.lit(reason).alias("reason"),
                     F.to_json(F.struct(*df.columns)).alias("raw_row"))


results, shootouts, former = bronze("results"), bronze("shootouts"), bronze("former_names")
counts = {"results_raw": results.count(), "shootouts_raw": shootouts.count()}

# 1. Types. try_cast returns NULL instead of failing on a bad value.
typed = results.select(
    F.col("date").try_cast("date").alias("match_date"),
    "home_team", "away_team",
    F.col("home_score").try_cast("int").alias("home_score"),
    F.col("away_score").try_cast("int").alias("away_score"),
    "tournament", "city", "country",
    F.col("neutral").try_cast("boolean").alias("neutral"),
)
required = ["match_date", "home_team", "away_team", "home_score", "away_score", "neutral"]
unparseable = typed.where(" OR ".join(f"{c} IS NULL" for c in required))
typed = typed.dropna(subset=required)

# 2. Exact duplicates: keep one row. 3. Same match key with different scores: no way to know the truth, drop all.
deduped = typed.dropDuplicates()
per_key = deduped.withColumn("rows_per_key", F.count("*").over(Window.partitionBy(*KEY)))
conflicting = per_key.where("rows_per_key > 1").drop("rows_per_key")
matches = per_key.where("rows_per_key = 1").drop("rows_per_key")

# 4. Venue. The host country is written with the name of the time (Soviet Union, Zaïre...):
# translate it with former_names.csv before checking that the home team really plays in its own country.
current_name = former.select(F.col("former").alias("country"), F.col("current").alias("country_current"))
matches = (
    matches.join(F.broadcast(current_name), "country", "left")
    .withColumn("country_current", F.coalesce("country_current", "country"))
    .withColumn("venue", F.when(F.col("neutral"), "neutral")
                .when(F.col("home_team") == F.col("country_current"), "home")
                .otherwise("home_unverified"))
    .withColumn("goal_diff", F.col("home_score") - F.col("away_score"))
    .withColumn("result", F.when(F.col("goal_diff") > 0, "H").when(F.col("goal_diff") < 0, "A").otherwise("D"))
    .withColumn("decade", (F.year("match_date") / 10).cast("int") * 10)
    .withColumn("match_type", F.when(F.col("tournament") == "Friendly", "friendly").otherwise("competitive"))
    .withColumn("is_outlier", F.abs("goal_diff") >= 10)  # real scores (Tahiti 30-0 Cook Islands), kept, flagged
    .select(*KEY, "home_score", "away_score", "goal_diff", "result", "tournament", "match_type",
            "city", "country", "country_current", "neutral", "venue", "decade", "is_outlier")
)

# 5. Shootouts: must belong to a known match. A shootout after a non-draw is a two-legged tie: kept, flagged.
shoot = shootouts.select(
    F.col("date").try_cast("date").alias("match_date"), "home_team", "away_team", "winner",
    F.when(F.col("first_shooter").isin("", "NA"), None).otherwise(F.col("first_shooter")).alias("first_shooter"),
)
shoot = shoot.join(matches.select(*KEY, (F.col("result") == "D").alias("match_was_draw")), KEY, "left")
orphan_shootouts = shoot.where("match_was_draw IS NULL").drop("match_was_draw")
shoot = shoot.where("match_was_draw IS NOT NULL")

rejected = (
    reject(unparseable, "results", "unparseable")
    .unionByName(reject(conflicting, "results", "conflicting_duplicate"))
    .unionByName(reject(orphan_shootouts, "shootouts", "no_matching_match"))
)

spark.sql("CREATE NAMESPACE IF NOT EXISTS polaris.football_silver")
matches.writeTo("polaris.football_silver.matches").createOrReplace()
shoot.writeTo("polaris.football_silver.shootouts").createOrReplace()
rejected.writeTo("polaris.football_silver.rejected").createOrReplace()

m = spark.table("polaris.football_silver.matches")
counts |= {
    "unparseable": unparseable.count(),
    "exact_duplicates": typed.count() - deduped.count(),
    "conflicting_duplicates": conflicting.count(),
    "matches_silver": m.count(),
    "home_team_not_in_host_country_raw": m.where("NOT neutral AND home_team <> country").count(),
    "venue_home_unverified": m.where("venue = 'home_unverified'").count(),
    "outliers_flagged": m.where("is_outlier").count(),
    "shootouts_orphan": orphan_shootouts.count(),
    "shootouts_after_non_draw": spark.table("polaris.football_silver.shootouts").where("NOT match_was_draw").count(),
    "shootouts_silver": spark.table("polaris.football_silver.shootouts").count(),
}
for name, value in counts.items():
    print(f"{name:40} {value:>8}")
assert counts["matches_silver"] + counts["unparseable"] + counts["exact_duplicates"] \
    + counts["conflicting_duplicates"] == counts["results_raw"], "rows lost between bronze and silver"
spark.table("polaris.football_silver.rejected").show(truncate=False)
spark.sql("SELECT venue, count(*) AS matches FROM polaris.football_silver.matches GROUP BY venue").show()
print(f"silver done in {time.time() - start:.1f} s")
spark.stop()
