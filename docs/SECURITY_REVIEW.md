# Local service trust boundaries

The original joblib/pickle artifact was inspected as bytes and archived. Deserialising pickle or joblib from an untrusted source can execute code. The new application has no legacy load path. A selected naive rule needs JSON parameters only. Locally trained sklearn pipelines use skops, a fixed list of expected additional types, a recorded SHA-256, exact scientific package versions, model format checks and feature names. Tests cover altered artifacts, unapproved types and serialized model round trips.

The dataset downloader uses a fixed HTTPS URL, reads only city_day.csv from the versioned ZIP and verifies the member hash before replacing the local file. It never extracts arbitrary paths. The API accepts typed fields, bounded query length/range, supported cities and models. Imports are a local CLI operation. The default service binds to loopback. The Docker example mounts data and models read-only.

Run directories and their metadata must be trusted. Checksums and library type constraints cannot authenticate files from a malicious local writer. Pure JSON baseline metadata is also trusted. Skops and scientific libraries still process local binary structures. The server has no authentication, rate limiting or multi-tenant isolation. Structured prediction logs contain research city, date and version; applications dealing with user locations would need a different privacy review.

## Checks performed

Ruff and mypy passed on the application. Bandit found one low-severity B404 advisory for importing subprocess to read the Git revision. The call uses a fixed git command with no shell or user-supplied arguments. Two line-level suppressions concern that same fixed command. Bandit's medium/high gate passed. pip-audit found no known vulnerabilities in the checked installed dependencies; it skipped the local editable project. This is a point-in-time advisory check. The hosted CI workflow has not run on this local branch.

## Independent review

Independent checks reproduced the fixed-command B404 advisory and zero known dependency advisories (editable application excluded). Gitleaks scanned the candidate history without findings. No new suppression was added. Fixed member access avoids ZIP path extraction; the network response and decompressed member are buffered before checksum verification, so acquisition assumes a trusted endpoint and sufficient memory. Registry checks are integrity checks inside a trusted local filesystem. No public-service load or penetration testing was performed.
