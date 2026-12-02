# Candidate resource measurements

Fit on the training side of the last validation fold, with one native-library thread. Forty warm predictions on one validation row include feature column selection and model transformation. RSS is a post-fit snapshot of the shared Python process, including pandas, imported libraries and allocator reuse. It is neither an isolated model footprint nor peak training memory. Bytes measure the skops representation, with zero executable artifact bytes for algebraic rules. Reproduce with `uv run python scripts/profile_models.py`.

| Candidate   |   Fit seconds |   Process RSS MiB |   Artifact bytes |   Median one-row ms |
|:------------|--------------:|------------------:|-----------------:|--------------------:|
| Persistence |        0      |           191.539 |                0 |              0.037  |
| Weekly      |        0      |           191.691 |                0 |              0.0067 |
| Rolling     |        0      |           191.691 |                0 |              0.0066 |
| OLS         |        0.0767 |           192.812 |            37866 |              8.6755 |
| Ridge-1     |        0.0531 |           193.637 |            38817 |              4.9482 |
| Ridge-100   |        0.0482 |           193.668 |            38819 |              6.2935 |
| Forest      |        4.7677 |           193.898 |          2771460 |             12.5711 |
| Boosting    |        0.5637 |           198.191 |           771731 |             10.6804 |
