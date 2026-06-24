# Ohio SOS Business Reports – S3 Automation

Downloads all files from the [Ohio Secretary of State Business Reports](https://www.ohiosos.gov/business/business-reports) "Report Downloads" section and delivers them to an S3 bucket. Runs automatically on the **second Sunday of each month** via AWS EventBridge.

## Architecture

```
EventBridge (cron: second Sunday @ 06:00 UTC)
        │
        ▼
  Lambda Function  ──scrapes──▶  ohiosos.gov/business/business-reports
        │
        └──uploads──▶  S3 Bucket  (s3://<bucket>/<prefix>/<filename>)
```

## Repository Layout

```
src/
  handler.py      # Lambda entry point
  scraper.py      # Page scraping + file download logic
tests/
  test_scraper.py # Unit tests
requirements.txt  # Python dependencies
template.yaml     # AWS SAM (CloudFormation) template
Makefile          # Build / deploy / invoke shortcuts
```

## Prerequisites

- [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
- AWS credentials configured (`aws configure`)
- An S3 bucket for SAM build artifacts (different from the reports bucket)

## Deploy

```bash
# First-time deploy (creates the Lambda, EventBridge rule, and optionally the S3 bucket)
make deploy \
  STACK=ohio-sos-business-reports \
  BUCKET=my-ohio-reports-bucket \
  SAM_BUCKET=my-sam-artifacts-bucket \
  REGION=us-east-1

# Optional: customise the S3 prefix (default: ohio-sos/business-reports/)
make deploy ... PREFIX=data/ohio/
```

## Configuration

| Env var | Required | Default | Description |
|---|---|---|---|
| `S3_BUCKET` | yes | – | Destination S3 bucket name |
| `S3_PREFIX` | no | `ohio-sos/business-reports/` | Key prefix inside the bucket |

These are set automatically from the SAM parameters during deployment.

## Manual Run

```bash
make invoke REGION=us-east-1
```

## Schedule

EventBridge cron expression: `cron(0 6 ? * SUN#2 *)`

Fires at **06:00 UTC on the second Sunday of each month**. The Lambda retries up to 2 times on failure (EventBridge retry policy).

## Local Development

```bash
pip install -r requirements.txt
python -m pytest tests/
```

To test the full scrape locally (requires network access):

```python
from src.scraper import fetch_report_links
for name, url in fetch_report_links():
    print(name, url)
```
