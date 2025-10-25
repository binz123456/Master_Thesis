---- Raw Data Source
SELECT COUNT(DISTINCT "user_name") AS unique_users FROM "wikipedia-events"
--------------------------------------------------------------------------
WITH user_edit_counts AS (
  SELECT
    "user_name",
    COUNT("id") AS user_total_edits,
  FROM "wikipedia-events"
  GROUP BY "user_name"
),

unique_counts AS (
  SELECT
  COUNT(DISTINCT "title") AS unique_titles,
  COUNT(DISTINCT "user_name") AS unique_users,
  AVG(user_total_edits) AS avg_edits_per_user
  FROM user_edit_counts
)

SELECT
(unique_titles * 1.0 / unique_users) AS avg_unique_pages_per_user,
avg_edits_per_user
FROM unique_counts

---- THETA Data Source
SELECT THETA_SKETCH_ESTIMATE(DS_THETA("theta_user_name")) AS unique_users FROM "wikipedia-events"
---------------------------------------------

WITH user_edit_counts AS (
  SELECT
    "user_name",
    COUNT("id") AS user_total_edits
  FROM "wikipedia-events"
  GROUP BY "user_name"
),

unique_counts AS (
  SELECT
    THETA_SKETCH_ESTIMATE(DS_THETA("theta_title")) AS unique_titles,
    THETA_SKETCH_ESTIMATE(DS_THETA("theta_user_name")) AS unique_users
  FROM "wikipedia-events"
),

aggregated_data AS (
  SELECT
    AVG(user_total_edits) AS avg_edits_per_user
  FROM user_edit_counts
)

SELECT
  (unique_counts.unique_titles * 1.0 / unique_counts.unique_users) AS avg_unique_pages_per_user,
  aggregated_data.avg_edits_per_user
FROM unique_counts, aggregated_data



---- HLL Data Source
SELECT HLL_SKETCH_ESTIMATE(DS_HLL("hll_user_name")) AS unique_users FROM "wikipedia-events"
---------------------------------------------

WITH user_edit_counts AS (
  SELECT
    "user_name",
    COUNT("id") AS user_total_edits
  FROM "wikipedia-events"
  GROUP BY "user_name"
),

unique_counts AS (
  SELECT
    HLL_SKETCH_ESTIMATE(DS_HLL("hll_title")) AS unique_titles,
    HLL_SKETCH_ESTIMATE(DS_HLL("hll_user_name")) AS unique_users
  FROM "wikipedia-events"
),

aggregated_data AS (
  SELECT
    AVG(user_total_edits) AS avg_edits_per_user
  FROM user_edit_counts
)

SELECT
  (unique_counts.unique_titles * 1.0 / unique_counts.unique_users) AS avg_unique_pages_per_user,
  aggregated_data.avg_edits_per_user
FROM unique_counts, aggregated_data

