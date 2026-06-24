"""
Lambda handler: scrape Ohio SOS Business Reports page and upload files to S3.
Triggered by EventBridge on the second Sunday of each month.
"""

import os
import logging
from scraper import fetch_report_links, download_file
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

S3_BUCKET = os.environ["S3_BUCKET"]
S3_PREFIX = os.environ.get("S3_PREFIX", "ohio-sos/business-reports/").rstrip("/") + "/"


def lambda_handler(event, context):
    s3 = boto3.client("s3")
    links = fetch_report_links()
    logger.info("Found %d report links", len(links))

    results = {"uploaded": [], "failed": []}

    for name, url in links:
        try:
            content, content_type = download_file(url)
            key = S3_PREFIX + name
            s3.put_object(
                Bucket=S3_BUCKET,
                Key=key,
                Body=content,
                ContentType=content_type,
            )
            logger.info("Uploaded s3://%s/%s", S3_BUCKET, key)
            results["uploaded"].append(key)
        except Exception as exc:
            logger.error("Failed to process %s (%s): %s", name, url, exc)
            results["failed"].append({"name": name, "url": url, "error": str(exc)})

    if results["failed"]:
        raise RuntimeError(
            f"Upload complete with errors: {len(results['failed'])} failed, "
            f"{len(results['uploaded'])} succeeded. "
            f"Failures: {results['failed']}"
        )

    logger.info("All %d files uploaded successfully.", len(results["uploaded"]))
    return results
