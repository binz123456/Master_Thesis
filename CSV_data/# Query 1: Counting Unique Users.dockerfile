# Query 1: Counting Unique Users
SELECT COUNT(DISTINCT "user_name") AS unique_users
FROM "wikipedia-events";
# Theta Sketch Query:
SELECT THETA_SKETCH_ESTIMATE(DS_THETA("theta_user_name")) AS unique_users
FROM "wikipedia-events-theta-sketch";
# HyperLogLog Query:
SELECT HLL_SKETCH_ESTIMATE(DS_HLL("hll_user_name")) AS unique_users
FROM "wikipedia-events-hll-sketch";

# Query 2: Counting Unique Titles​
SELECT COUNT(DISTINCT "title") AS unique_titles
FROM "wikipedia-events";
# Theta Sketch Query:
SELECT THETA_SKETCH_ESTIMATE(DS_THETA("theta_title")) AS unique_titles
FROM "wikipedia-events-theta-sketch";
# HyperLogLog Query:
SELECT HLL_SKETCH_ESTIMATE(DS_HLL("hll_title")) AS unique_titles​
FROM "wikipedia-events-hll-sketch";

# Use Case 3: Average Number of Unique Pages per Unique Users & Average Edits per Unique Users​
WITH unique_counts AS (​
    SELECT​
        COUNT(DISTINCT "title") AS unique_titles,​
        COUNT(DISTINCT "user_name") AS unique_users,​
        COUNT("id") AS total_edits​
    FROM "wikipedia-events"​
)​
SELECT ​
    (unique_titles * 1.0 / unique_users) AS avg_unique_pages_per_user,​
    (total_edits * 1.0 / unique_users) AS avg_edits_per_user​
FROM unique_counts;
​

# Theta Sketch Query:​
WITH unique_counts AS (​
    SELECT​
        THETA_SKETCH_ESTIMATE(DS_THETA("theta_title")) AS unique_titles,​
        THETA_SKETCH_ESTIMATE(DS_THETA("theta_user_name")) AS unique_users,​
        COUNT("id") AS total_edits​
    FROM "wikipedia-events-theta-sketch"​
)​
SELECT ​
    (unique_titles * 1.0 / unique_users) AS avg_unique_pages_per_user,​
    (total_edits * 1.0 / unique_users) AS avg_edits_per_user​
FROM unique_counts;
# HyperLogLog Query:​
WITH unique_counts AS (​
    SELECT​
        HLL_SKETCH_ESTIMATE(DS_HLL("hll_title")) AS unique_titles,​
        HLL_SKETCH_ESTIMATE(DS_HLL("hll_user_name")) AS unique_users,​
        COUNT("id") AS total_edits​
    FROM "wikipedia-events-hll-sketch"​
)​
SELECT ​
    (unique_titles * 1.0 / unique_users) AS avg_unique_pages_per_user,​
    (total_edits * 1.0 / unique_users) AS avg_edits_per_user​
FROM unique_counts;​