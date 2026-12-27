# RP-17 · Interactive research tree

Open [the standalone tree](../../docs/index.html) in a browser. It works from disk without a server, CDN or telemetry. Keep JavaScript enabled or use the [Markdown index](../../research/README.md). The HTML contains the reviewed register and minimal public timeline fields. Following links to sources, commits and reports requires connectivity.

## Explore the evidence

Choose a node to see its question, interpretation, decision and links. Plus and minus open or close branches. Search matches IDs, questions, conclusions and status terms. Filters intersect. Ancestors remain visible for context. Tab reaches every control. Up, Down, Home and End move between visible nodes. Enter or Space selects a node. Escape closes the filters or mobile detail dialog. A dashed outline denotes a proposal. The engineering view reports tooling progress separately from scientific outcomes.

## Update once

Edit [the reviewed register](../../research/records.json) and the underlying study records. Never maintain separate tree or navigation data by hand. List the study ID, program, parent, dependency IDs, title, kind, stage, question, scientific outcome, review, workflow, decision, interpretation, open questions, next decision, evidence filenames and named HTTPS sources. Each completed thread needs the frozen plan, referee ruling, strategy and machine-readable evidence. Use the first evidence file as the Markdown entry point. Proposed children link to evidence in their parent folder. They must remain untested with pending review and a deferred or outstanding owner decision.

Each program points to its area directory. Engineering paths name tracked documentation within the pipeline. See the constants in [build.py](build.py) for accepted values including negative, null and inconclusive findings. Commit the referenced evidence and engineering pages first so links can pin their exact versions. Preserve initial plan commits. From a full Git checkout run the following with Python 3.11.

```sh
python3 research-pipeline/tree/build.py
python3 research-pipeline/tree/build.py --check
python3 -m unittest discover -s research-pipeline -p test_tree.py -v
```

The builder accepts allowlisted fields and rejects missing, empty or changed evidence, duplicate IDs, invalid references, cycles, inconsistent states, known sensitive patterns and stale generated files. It checks registered plans against Git, compares review status with each referee and checks recorded paired decisions and mixed reproduction targets when present. Free-text interpretations, source licensing and external link availability need human review. A pattern check cannot guarantee privacy. No controller directories are read. Only the date, ID, event number, role and state of recognized public log entries are parsed. Repeated event numbers within a thread count once. A timeline records workflow history, including failed attempts. It provides no new statistical observations.

## Browser verification

The separate [browser test](browser.py) uses Python Playwright 1.49.1 with an installed Chrome browser. Pass `--channel chromium` to use Playwright's own Chromium installation. It loads the local page, checks navigation and rendering without network requests, and optionally writes desktop and mobile PNGs.

```sh
python3 research-pipeline/tree/browser.py --screenshots docs/screenshots
```

Only commit reviewed captures. The generated HTML is compatible with a static Pages directory. The build does not enable hosting or upload files.
