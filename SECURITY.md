# Security policy

## Reporting a vulnerability

Please report privately through GitHub's "Report a vulnerability" (private security advisory) on this repository. Do not open a public issue, and do not include real customer data, tokens or keys. A synthetic reproduction is ideal.

We aim to acknowledge a report within 3 business days and to agree on a fix and disclosure timeline with you.

## Supported versions

| Version | Supported |
|---|---|
| Latest release | Yes |
| Older releases | No |

## What counts

In scope: the `fl` command line, the local comments API that `fl serve` runs on 127.0.0.1, the generated review board file, and the skill in `skill/figma-lite/`. The threats and the tests that cover them are in [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md).
