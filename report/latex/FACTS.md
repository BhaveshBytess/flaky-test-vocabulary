# FACTS SHEET (generated from results/; the ONLY numbers allowed in the report)

## E1 replication, 10-fold stratified CV (mean over folds)

| dataset               | model                 |   precision |   recall |    f1 |    mcc |   roc_auc |
|:----------------------|:----------------------|------------:|---------:|------:|-------:|----------:|
| pinto_balanced        | random_forest         |       0.988 |    0.919 | 0.952 |  0.91  |     0.989 |
| pinto_balanced        | decision_tree         |       0.925 |    0.92  | 0.922 |  0.846 |     0.923 |
| pinto_balanced        | naive_bayes           |       0.964 |    0.849 | 0.902 |  0.823 |     0.954 |
| pinto_balanced        | svm                   |       0.975 |    0.946 | 0.96  |  0.923 |     0.991 |
| pinto_balanced        | knn                   |       0.944 |    0.95  | 0.947 |  0.893 |     0.981 |
| pinto_balanced        | logistic_regression   |       0.974 |    0.944 | 0.958 |  0.919 |     0.991 |
| pinto_balanced        | project_only_baseline |       1     |    0.817 | 0.899 |  0.831 |     0.944 |
| pinto_project_matched | random_forest         |       0.943 |    0.974 | 0.958 |  0.881 |     0.989 |
| pinto_project_matched | decision_tree         |       0.918 |    0.934 | 0.925 |  0.791 |     0.892 |
| pinto_project_matched | naive_bayes           |       0.952 |    0.88  | 0.914 |  0.784 |     0.955 |
| pinto_project_matched | svm                   |       0.956 |    0.969 | 0.962 |  0.896 |     0.988 |
| pinto_project_matched | knn                   |       0.906 |    0.961 | 0.932 |  0.805 |     0.965 |
| pinto_project_matched | logistic_regression   |       0.95  |    0.973 | 0.961 |  0.89  |     0.989 |
| pinto_project_matched | project_only_baseline |       0.641 |    0.839 | 0.723 | -0.026 |     0.607 |

Holdout 80/20 RF on pinto_balanced: {'precision': 0.974, 'recall': 0.921, 'f1': 0.947, 'accuracy': 0.948, 'mcc': 0.898, 'n': 561, 'n_flaky': 280, 'roc_auc': 0.988}

Dataset profile: {'pinto_balanced_projects_with_both_classes': 5, 'pinto_balanced_projects': 22, 'flaky_tests_in_projects_without_nonflaky': 1145, 'tests_listed_in_both_classes': 9, 'duplicate_code_rows': 29, 'duplicate_code_groups_with_conflicting_labels': 0}

Pinto words rank (info gain): [('job', 1), ('id', 2), ('action', 3), ('oozie', 4), ('table', 5), ('services', 7), ('cluster', 28), ('sleep', 249), ('thread', 1033)]

Top-20 tokens share in top project: [('job', 'oozie', 0.97), ('id', 'oozie', 0.68), ('action', 'oozie', 0.91), ('oozie', 'oozie', 1.0), ('table', 'oozie', 0.74), ('coord', 'oozie', 1.0), ('services', 'oozie', 0.97), ('workflow', 'oozie', 1.0), ('bean', 'oozie', 0.97), ('coordinator', 'oozie', 1.0), ('xml', 'oozie', 0.92), ('app', 'oozie', 0.9), ('executor', 'oozie', 0.74), ('wf', 'oozie', 1.0), ('service', 'oozie', 0.77), ('status', 'oozie', 0.74), ('exception', 'oozie', 0.35), ('jpa', 'oozie', 1.0), ('record', 'oozie', 0.88), ('running', 'oozie', 0.88)]

## E2a within vs cross (project-matched data; out-of-fold pooled)

| model               | regime                     |   precision |   recall |    f1 |   mcc |   roc_auc |
|:--------------------|:---------------------------|------------:|---------:|------:|------:|----------:|
| logistic_regression | within_project_mixed       |       0.949 |    0.973 | 0.961 | 0.89  |     0.988 |
| logistic_regression | cross_project              |       0.801 |    0.673 | 0.731 | 0.364 |     0.748 |
| logistic_regression | cross_project_vocab>=3proj |       0.793 |    0.663 | 0.722 | 0.343 |     0.736 |
| random_forest       | within_project_mixed       |       0.943 |    0.974 | 0.958 | 0.881 |     0.99  |
| random_forest       | cross_project              |       0.849 |    0.656 | 0.74  | 0.431 |     0.803 |
| random_forest       | cross_project_vocab>=3proj |       0.842 |    0.701 | 0.765 | 0.452 |     0.793 |

Per-project recall (logistic regression, projects with >=10 flaky):

| project     |   cross_project |   cross_project_vocab>=3proj |   within_project_mixed |
|:------------|----------------:|-----------------------------:|-----------------------:|
| achilles    |            0.6  |                         0.64 |                   1    |
| hadoop      |            0.94 |                         0.93 |                   0.94 |
| hbase       |            0.82 |                         0.79 |                   0.94 |
| ninja       |            0.83 |                         0.78 |                   0.94 |
| okhttp      |            0.62 |                         0.64 |                   0.98 |
| oozie       |            0.61 |                         0.59 |                   0.99 |
| oryx        |            0.85 |                         0.77 |                   0.92 |
| spring-boot |            0.43 |                         0.5  |                   0.93 |
| togglz      |            0.45 |                         0.45 |                   0.82 |
| wro4j       |            0.1  |                         0    |                   0.7  |

## E2b strict within-project (5-fold inside one project)

| project   | model               |   n_flaky |   n_nonflaky |   precision |   recall |    f1 |
|:----------|:--------------------|----------:|-------------:|------------:|---------:|------:|
| hadoop    | logistic_regression |       234 |          234 |       0.923 |    0.922 | 0.921 |
| hadoop    | random_forest       |       234 |          234 |       0.953 |    0.884 | 0.917 |
| hbase     | logistic_regression |        71 |           71 |       0.987 |    0.945 | 0.964 |
| hbase     | random_forest       |        71 |           71 |       0.987 |    0.93  | 0.957 |
| okhttp    | logistic_regression |        66 |           66 |       0.971 |    0.97  | 0.97  |
| okhttp    | random_forest       |        66 |           66 |       0.957 |    0.97  | 0.963 |
| oozie     | logistic_regression |       856 |          314 |       0.996 |    1     | 0.998 |
| oozie     | random_forest       |       856 |          314 |       0.999 |    1     | 0.999 |

## E2c external (unseen projects only)

| train                 | test         | model               | vocabulary   |   precision |   recall |    f1 |    mcc |   roc_auc |     n |   n_flaky |   n_test_projects |   flaky_share_in_test |
|:----------------------|:-------------|:--------------------|:-------------|------------:|---------:|------:|-------:|----------:|------:|----------:|------------------:|----------------------:|
| pinto_balanced        | idoft        | logistic_regression | all words    |       0.873 |    0.203 | 0.33  |  0.055 |     0.528 |  3422 |      2844 |               286 |                 0.831 |
| pinto_balanced        | flakeflagger | logistic_regression | all words    |       0.028 |    0.432 | 0.053 |  0.041 |     0.554 |  6043 |       118 |                 6 |                 0.02  |
| pinto_balanced        | idoft        | random_forest       | all words    |       0.812 |    0.102 | 0.181 | -0.018 |     0.511 |  3422 |      2844 |               286 |                 0.831 |
| pinto_balanced        | flakeflagger | random_forest       | all words    |       0.04  |    0.28  | 0.07  |  0.059 |     0.507 |  6043 |       118 |                 6 |                 0.02  |
| pinto_balanced        | idoft        | logistic_regression | >=3 projects |       0.848 |    0.268 | 0.408 |  0.027 |     0.507 |  3422 |      2844 |               286 |                 0.831 |
| pinto_balanced        | flakeflagger | logistic_regression | >=3 projects |       0.026 |    0.424 | 0.049 |  0.032 |     0.555 |  6043 |       118 |                 6 |                 0.02  |
| pinto_balanced        | idoft        | random_forest       | >=3 projects |       0.81  |    0.164 | 0.272 | -0.025 |     0.513 |  3422 |      2844 |               286 |                 0.831 |
| pinto_balanced        | flakeflagger | random_forest       | >=3 projects |       0.026 |    0.246 | 0.047 |  0.022 |     0.507 |  6043 |       118 |                 6 |                 0.02  |
| pinto_project_matched | idoft        | logistic_regression | all words    |       0.835 |    0.39  | 0.532 |  0.008 |     0.505 |  3433 |      2853 |               287 |                 0.831 |
| pinto_project_matched | flakeflagger | logistic_regression | all words    |       0.027 |    0.619 | 0.052 |  0.094 |     0.664 | 12428 |       126 |                 8 |                 0.01  |
| pinto_project_matched | idoft        | random_forest       | all words    |       0.862 |    0.302 | 0.447 |  0.053 |     0.51  |  3433 |      2853 |               287 |                 0.831 |
| pinto_project_matched | flakeflagger | random_forest       | all words    |       0.041 |    0.508 | 0.075 |  0.116 |     0.634 | 12428 |       126 |                 8 |                 0.01  |
| pinto_project_matched | idoft        | logistic_regression | >=3 projects |       0.84  |    0.434 | 0.572 |  0.02  |     0.514 |  3433 |      2853 |               287 |                 0.831 |
| pinto_project_matched | flakeflagger | logistic_regression | >=3 projects |       0.027 |    0.635 | 0.051 |  0.093 |     0.668 | 12428 |       126 |                 8 |                 0.01  |
| pinto_project_matched | idoft        | random_forest       | >=3 projects |       0.858 |    0.344 | 0.491 |  0.052 |     0.508 |  3433 |      2853 |               287 |                 0.831 |
| pinto_project_matched | flakeflagger | random_forest       | >=3 projects |       0.035 |    0.564 | 0.065 |  0.109 |     0.641 | 12428 |       126 |                 8 |                 0.01  |

## E3 rare failure

{
 "matched_tests": 7153,
 "pinto_nonflaky_matched": 7015,
 "pinto_nonflaky_but_flakeflagger_flaky": 39,
 "share_relabelled": 0.00555951532430506,
 "relabelled_inside_pinto_balanced_sample": 2,
 "pinto_flaky_matched": 138,
 "pinto_flaky_but_flakeflagger_nonflaky": 73,
 "model_predictions": {
  "logistic_regression": {
   "share_of_relabelled_tests_predicted_flaky": 0.3333333333333333,
   "share_of_confirmed_stable_tests_predicted_flaky": 0.029243119266055047
  },
  "random_forest": {
   "share_of_relabelled_tests_predicted_flaky": 0.02564102564102564,
   "share_of_confirmed_stable_tests_predicted_flaky": 0.0022935779816513763
  }
 }
}
| project      |   matched_nonflaky |   flaky_in_flakeflagger |
|:-------------|-------------------:|------------------------:|
| hector       |                 79 |                      17 |
| logback      |                371 |                       7 |
| wro4j        |                912 |                       6 |
| undertow     |                153 |                       5 |
| spring-boot  |                424 |                       1 |
| assertj-core |               4343 |                       1 |
| commons-exec |                 36 |                       1 |
| zxing        |                217 |                       1 |

## E4 flakycat: n=451, projects=167, classes={'Async wait': 125, 'Test order dependency': 103, 'Other': 51, 'Unordered collections': 51, 'Concurrency': 48, 'Time': 42, 'Network': 31}

| dataset   | model               |   macro_f1 |   macro_f1_sd |   weighted_f1 |   accuracy |   cross_project_macro_f1 |   cross_project_accuracy |
|:----------|:--------------------|-----------:|--------------:|--------------:|-----------:|-------------------------:|-------------------------:|
| flakycat  | logistic_regression |      0.586 |         0.051 |         0.627 |      0.638 |                    0.479 |                    0.501 |
| flakycat  | svm                 |      0.584 |         0.058 |         0.624 |      0.635 |                    0.458 |                    0.488 |
| flakycat  | random_forest       |      0.499 |         0.051 |         0.553 |      0.606 |                    0.37  |                    0.481 |
| flakycat  | complement_nb       |      0.53  |         0.048 |         0.575 |      0.582 |                    0.395 |                    0.406 |
| flakycat  | dummy_most_frequent |      0.062 |         0     |         0.12  |      0.277 |                    0.038 |                    0.16  |
| flakycat  | dummy_stratified    |      0.151 |         0.042 |         0.191 |      0.193 |                    0.14  |                    0.186 |

Per-class (best model, single 5-fold run):

| class                 |   precision |   recall |    f1 |   support |
|:----------------------|------------:|---------:|------:|----------:|
| Async wait            |       0.573 |    0.72  | 0.638 |       125 |
| Test order dependency |       0.773 |    0.728 | 0.75  |       103 |
| Other                 |       0.439 |    0.353 | 0.391 |        51 |
| Unordered collections |       0.717 |    0.843 | 0.775 |        51 |
| Concurrency           |       0.433 |    0.271 | 0.333 |        48 |
| Time                  |       0.743 |    0.619 | 0.675 |        42 |
| Network               |       0.419 |    0.419 | 0.419 |        31 |

Top words:
- Async wait: sleep, thread, service, wait, workflow, transport, url, spy
- Concurrency: thread, pool, join, threads, function, future, journal, log
- Network: socket, http, address, network, port, server, configuration, send
- Other: random, file, runtime, memory, details, generator, filename, runner
- Test order dependency: naming, dir, test, ais, exec, factory, lookup, bench
- Time: time, date, duration, timestamp, millis, nanos, nano, long
- Unordered collections: json, field, graph, enum, list, object, map, iterator

## E4 idoft: n=3080, projects=285, classes={'implementation-dependent': 1562, 'order-dependent': 909, 'non-deterministic': 415, 'non-idempotent-outcome': 194}

| dataset   | model               |   macro_f1 |   macro_f1_sd |   weighted_f1 |   accuracy |   cross_project_macro_f1 |   cross_project_accuracy |
|:----------|:--------------------|-----------:|--------------:|--------------:|-----------:|-------------------------:|-------------------------:|
| idoft     | logistic_regression |      0.853 |         0.014 |         0.879 |      0.879 |                    0.319 |                    0.539 |
| idoft     | svm                 |      0.85  |         0.013 |         0.877 |      0.877 |                    0.316 |                    0.538 |
| idoft     | random_forest       |      0.831 |         0.015 |         0.857 |      0.862 |                    0.253 |                    0.535 |
| idoft     | complement_nb       |      0.784 |         0.017 |         0.82  |      0.819 |                    0.337 |                    0.533 |
| idoft     | dummy_most_frequent |      0.168 |         0     |         0.341 |      0.507 |                    0.165 |                    0.507 |
| idoft     | dummy_stratified    |      0.263 |         0.016 |         0.378 |      0.376 |                    0.224 |                    0.353 |

Per-class (best model, single 5-fold run):

| class                    |   precision |   recall |    f1 |   support |
|:-------------------------|------------:|---------:|------:|----------:|
| implementation-dependent |       0.922 |    0.934 | 0.928 |      1562 |
| order-dependent          |       0.85  |    0.852 | 0.851 |       909 |
| non-deterministic        |       0.784 |    0.788 | 0.786 |       415 |
| non-idempotent-outcome   |       0.924 |    0.814 | 0.866 |       194 |

Top words:
- implementation-dependent: configuration, json, to, statement, simple, field, optional, type
- non-deterministic: interface, executor, scenario, server, address, timeout, pdb, thread
- non-idempotent-outcome: successful, this, iterations, counter, rpc, invocation, ext, that
- order-dependent: naming, pd, country, assertions, spring, dependency, mqtt, ais

FlakyCat confusion matrix (rows=true, cols=pred):

|                       |   Async wait |   Test order dependency |   Other |   Unordered collections |   Concurrency |   Time |   Network |
|:----------------------|-------------:|------------------------:|--------:|------------------------:|--------------:|-------:|----------:|
| Async wait            |           90 |                       5 |       5 |                       3 |             9 |      7 |         6 |
| Test order dependency |           12 |                      75 |       3 |                       4 |             2 |      0 |         7 |
| Other                 |           13 |                       5 |      18 |                       7 |             5 |      1 |         2 |
| Unordered collections |            3 |                       3 |       2 |                      43 |             0 |      0 |         0 |
| Concurrency           |           19 |                       4 |       9 |                       0 |            13 |      1 |         2 |
| Time                  |            9 |                       2 |       2 |                       1 |             1 |     26 |         1 |
| Network               |           11 |                       3 |       2 |                       2 |             0 |      0 |        13 |
