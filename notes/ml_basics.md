# Machine Learning Basics

## Supervised vs Unsupervised Learning
Supervised learning trains on labeled input-output pairs (e.g., predicting house prices or spam detection). Unsupervised learning finds hidden structure in unlabeled data (e.g., K-Means clustering or PCA).

## Overfitting and Regularization
Overfitting happens when a model memorizes noise in the training set and performs poorly on unseen test data. Common fixes include L1/L2 regularization, dropout, cross-validation, and gathering more data.

## Evaluation Metrics
For imbalanced classification, precision and recall matter more than raw accuracy. For intermittent count forecasting with zero-sale days, WMAPE avoids division-by-zero errors that break standard MAPE.
