# Research lab

An independent laboratory for computational reproduction and research on adaptive learning.

[Research protocol](research/PROTOCOL.md) · [Experiment index](research/adaptive-learning/00-home/index.md) · [Local queue](research-pipeline/README.md) · [Compatibility checks](research-pipeline/VERIFICATION.md)

**BR-001 is blocked at source intake.** The first question concerns how people update predictions after surprising observations in two statistical contexts. The [source review](research/adaptive-learning/experiments/br-001/SCOUT.md) identifies the published test. No new behavioral estimates are available.

Run from the repository root with Python 3.11.

```sh
python3 -m unittest discover -s research-pipeline -v
python3 research/adaptive-learning/experiments/br-001/sources.py --metadata-only
```

The tests run offline. The second command downloads public references into an ignored cache and checks them. See the [source manifest](research/adaptive-learning/experiments/br-001/ARTIFACTS.md) for the separate archive requirement.
