# OpenRoute · Check before you code

**[Open the guide](https://tryu-ai.github.io/where-to-contribute/#en)** · [中文体验](https://tryu-ai.github.io/where-to-contribute/#zh) · [中文说明](README.zh.md) · [Study](STUDY.md) · [Aggregate counts](cohorts.json)

One SDK merged **139 of 142** non-draft PRs carrying outside relationship labels in 28 days. Its [contribution guide](https://github.com/openai/openai-agents-python/blob/main/CONTRIBUTING.md) limits PRs to repository collaborators. That 97.9% is a terrible way to decide whether you should submit.

Check the rules alongside the numbers for **60 public projects** in robotics, ML tooling, agents, vision and geospatial computing. Search by name, compare windows, and follow the source links. No sign-in. Download [index.html](index.html) to explore offline.

![Project view with current policy and historical data](preview.png)

## Try three checks

- [LeRobot](https://tryu-ai.github.io/where-to-contribute/#en/huggingface/lerobot) has a dedicated AI policy. See how to disclose substantial assistance and retain human responsibility.
- [MCP Python SDK](https://tryu-ai.github.io/where-to-contribute/#en/modelcontextprotocol/python-sdk) explains assignment, exceptions and the help wanted label. A zero in a historical cohort cannot settle what maintainers welcome today.
- [TorchGeo](https://tryu-ai.github.io/where-to-contribute/#en/torchgeo/torchgeo) illustrates why a disclosure option in a PR template does not establish permission. Read the policy itself.

The data snapshot and 76 file references were reviewed on 13 Dec 2026 UTC. Notes are selective. Nine cards explicitly lack a verified rule. Four more point to further guidance. Check the live repository and organization rules before acting. No card grants permission. No filing bot, grade for maintainers or individual leaderboard.

## What changed?

Across two four-week creation windows we found **27,199 public PRs**. The main cohort uses non-draft User accounts carrying specific outside labels at observation. Such labels cannot establish outsider status, employer, experience, model use or whether the project was accepting unsolicited changes.

Of 22 projects with at least 20 eligible PRs per window, **19 had a lower 28-day merge share**. In **13** of those, the **number** merged actually rose. The paired median change was −16.84 percentage points. These are selected projects and time periods. This study cannot identify the effect of AI or predict anyone’s chance of merging.

- [Methods, alternative cohorts and limits](STUDY.md) · [Local plan](protocol.md) · [Policy index](guidance.json) · [Summary](summary.json)
- Rebuild the statistics and application with Python 3.11 or newer. The independent check uses SQLite through Python. The optional UI test uses Playwright with Chrome.

```sh
python3 analyze.py
python3 tests/recount.py
python3 build.py
python3 tests/ui.py
```

This open study uses public project-level data and AI-assisted analysis, code, writing and translation. No endorsement by GitHub or any listed project. [Credits and boundaries](NOTICE). If a policy changes, a reference to the newer public document is welcome in [project issues](https://github.com/tryu-ai/where-to-contribute/issues). Do not upload private messages or personal data.
