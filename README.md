# Global Health Watch
**Health Imprints · version 0.1**

A searchable reading list for public health communicators and researchers.
Use it to spot agency announcements, then open the originals before reporting.

## Start here

Open index.html in a browser for the included snapshot. Click a headline to read
its source. Search titles for a location or topic and narrow by agency.
The downloaded page stays fixed until regenerated. No Claude key is needed.

## Refresh on a computer

Install Python 3.12 and open a terminal inside the extracted folder.

Windows
```
py -3.12 -m pip install -r requirements.txt
py -3.12 -m unittest
py -3.12 watch.py
```

macOS or Linux
```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python watch.py
```

Reopen index.html. Keep history.json to compare with the preceding run.
The first successful check for each source establishes a baseline. Subsequent
checks highlight new URLs and changed titles for one run. Changes inside an
article alone are missed. Removing history.json resets all comparisons.

## Publish and schedule

Create an empty repository called global-health-watch under your GitHub account.
Review the MIT licence and all files before making them public. Add the extracted
contents at the repository root, including .github/workflows/watch.yml.
The hidden folder can be missed by drag and drop. GitHub Desktop can commit
the full folder. The zip file alone will not run.

With Actions enabled, run Global Health Watch manually from Actions on the
default branch. The included schedule requests 06:09 UTC daily (07:09 in
Nigeria). Jobs can be delayed. The workflow needs permission to push index.html
and history.json to that branch. Check the run log and source status after setup.
For manual operation only, omit the workflow. Download index.html to read it.
The workflow does not deploy a website or send alerts.

## Coverage and limitations

The collector reads WHO Disease Outbreak News, US CDC newsroom and Health
Alert Network archive listings, the UNICEF press centre and Africa CDC news.
It keeps up to 15 dated links per listing. Sources may be incomplete, stale
or blocked. Listing dates may reflect metadata changes. Verify dates directly.
Older means the newest returned date is over 30 days old. A failed check shows
cached rows if available, otherwise Unavailable. Total failure exits with an
error. Always check the snapshot timestamp and agency pages.

These are editorial leads. Review relevance to Nigeria and Africa, verify dates,
location, affected groups, evidence strength and official advice. Record the
previous report, material change and dated citations before writing a summary.
The tool does not assess risk, confirm cases, generate guidance or replace
professional surveillance. It runs independently of private ChatGPT tasks.

## Contribute

Report a broken listing with the public URL, observation date and expected
behaviour. Include a small synthetic test with parser changes. Never submit
patient information or credentials. The MIT licence applies to project code.
Agency titles and linked material remain with their respective owners.
