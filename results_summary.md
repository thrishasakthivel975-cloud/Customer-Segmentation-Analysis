# Customer Segmentation Analysis - Results

- Original records: 2240
- Records after removing exact duplicates: 2240
- Exact duplicate rows found: 0
- Missing Income values filled with median: 24
- Selected cluster count: 2
- Silhouette score for selected model: 0.2965

## Segment profile
|   Cluster |   Customer_Count |   Average_Age |   Average_Income |   Average_Total_Spend |   Average_Total_Purchases |   Average_Recency |   Average_Web_Visits |   Average_Deal_Purchases |   Average_Campaign_Acceptances | Segment_Name        |
|----------:|-----------------:|--------------:|-----------------:|----------------------:|--------------------------:|------------------:|---------------------:|-------------------------:|-------------------------------:|:--------------------|
|         0 |              924 |         47.15 |          72253.2 |               1198.37 |                     19.41 |             49.31 |                 3.59 |                     1.84 |                           0.77 | High Spend Segment  |
|         1 |             1316 |         43.82 |          38184.7 |                189.74 |                      7.71 |             48.97 |                 6.53 |                     2.66 |                           0.22 | Lower Spend Segment |

## Cluster evaluation
|   k |   inertia |   silhouette_score |
|----:|----------:|-------------------:|
|   2 |  12408.9  |             0.2965 |
|   3 |  10670    |             0.2555 |
|   4 |   9779.54 |             0.2076 |
|   5 |   8949.31 |             0.1928 |
|   6 |   8382.1  |             0.1943 |
|   7 |   7853.02 |             0.189  |

## Interpretation note
Segment names are assigned by ranking the clusters' average total spend. They are descriptive labels, not pre-existing customer categories.
