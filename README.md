# Margdarshan Recruitment Intelligence (MORI)
V1.0 starter — independent open-source recruitment calendar for India. No API keys or paid services required for local use.

## Run locally
Requires Python 3.10+. Run `python -m http.server 8000` from this directory and visit http://localhost:8000. Run `python -m unittest discover -s tests` for parser tests. Run `python monitor.py` to check configured official sources.

## GitHub deployment
Upload the extracted files including `.github/workflows/monitor.yml` to the repository (retain existing MIT LICENSE). In Settings > Pages select Deploy from a branch, main, /(root). In Actions enable the monitor workflow and run it manually. Hourly schedules are best effort, may be delayed or disabled, and require repository write permissions for the workflow. If browser upload omits hidden folders, create the workflow separately using GitHub's file editor.

## Data and review
`data/sources.json` contains official source URLs. The monitor respects robots.txt, records failures, deduplicates candidate links and detects changes to extracted links, not PDF content. Candidates are not verified vacancies. Dynamic pages and generic links may require manual inspection. `data/notices.json` starts empty intentionally. Add reviewed records with organization, title, branches (array of ME/EE/EC/CE/CH/CS/IN), deadline, exam_date, result_date, source_url, apply_url, admit_card_url and result_url. Use ISO dates and null for unknown values. Confirm dates and links manually from official notices before publication. No personal data should be collected. This is not a comprehensive government exam database or eligibility decision engine.

## Contributing
Open an issue or pull request with an official source and reproducible evidence. Run tests before submitting. Do not commit secrets or proprietary material. Existing repository MIT license applies after owner review.
