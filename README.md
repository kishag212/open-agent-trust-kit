# Open Agent Trust Kit

An open-source, plain-language safety assessment toolkit for small nonprofits, clinics, community groups, and small businesses using AI agents connected to email, CRM, scheduling, or workflow systems.

The kit turns a structured control assessment into:

- an overall trust score and risk rating;
- critical and high-risk findings that need immediate attention;
- evidence gaps that should be investigated;
- practical remediation guidance; and
- a portable Markdown or JSON report.

This is an early public prototype created to explore a larger goal: making independent AI-agent evaluation affordable and usable for organizations without dedicated security or AI-governance teams.

## Try the browser demo

Open [`docs/index.html`](docs/index.html), paste an assessment, run the audit, and download the report. No information leaves the browser.

## Run the command-line tool

The CLI uses only the Python standard library (Python 3.10+).

```bash
PYTHONPATH=src python -m trustkit assess examples/community-clinic-agent.json
PYTHONPATH=src python -m trustkit assess examples/community-clinic-agent.json --format json
```

## Assessment model

Each assessment records evidence for controls in six areas:

1. Identity and access
2. Data protection and consent
3. Prompt-injection resistance
4. Action safety
5. Human oversight
6. Monitoring and change control

Controls are marked `pass`, `fail`, or `unknown`. Failed controls reduce the score according to severity; unknown controls create a smaller evidence-gap penalty. A failed critical control also caps the rating at `High`, because a strong average must not hide a dangerous failure.

The score is a screening aid, not a certification, penetration test, or legal determination. Organizations should investigate findings in context and obtain qualified help where needed.

## Project principles

- **Useful without a security department.** Findings use plain language and concrete next actions.
- **Evidence over promises.** Every control should point to a test, configuration, screenshot, log, or review.
- **Community-controlled.** Assessment data stays with the organization running the tool.
- **Open and adaptable.** Controls, scoring, examples, and documentation are public.
- **No false seal of approval.** A score supports decisions; it does not guarantee safety.

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Roadmap

- guided assessment questionnaire for nontechnical users;
- reusable test scenarios for email, CRM, and scheduling agents;
- signed assessment snapshots and change-detection comparisons;
- multilingual guidance and accessibility review;
- community pilot program with nonprofits and small organizations; and
- interoperable exports for auditors, funders, and technology vendors.

## License

Code is released under the [Mozilla Public License 2.0](LICENSE). Documentation and assessment guidance are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Maintainer

Kisha Wright-Banks — [GitHub](https://github.com/kishag212) · [LinkedIn](https://www.linkedin.com/in/kisha-wright-banks-872b0a37)

