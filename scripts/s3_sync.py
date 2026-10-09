
#!/usr/bin/env python3

import argparse
import logging
import os
import sys
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


def main():
    parser = argparse.ArgumentParser(
        description="Upload files to S3, skipping existing objects."
    )
    parser.add_argument("--source", required=True, help="Local source directory")
    parser.add_argument("--bucket", required=True, help="Destination S3 bucket")
    parser.add_argument("--prefix", default="", help="Optional S3 key prefix")
    parser.add_argument("--kms-key-id", default="", help="Optional KMS key ID or ARN")
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    if not source.is_dir():
        print(f"Source directory does not exist: {source}", file=sys.stderr)
        return 2

    Path("logs").mkdir(exist_ok=True)
    log_file = Path("logs") / "s3_sync.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout),
        ],
    )

    s3 = boto3.client("s3")
    uploaded = 0
    skipped = 0
    failed = 0

    logging.info("Starting sync: %s -> s3://%s/%s",
                 source, args.bucket, args.prefix)

    for path in source.rglob("*"):
        if not path.is_file():
            continue

        relative = path.relative_to(source).as_posix()
        key = "/".join(
            part for part in [args.prefix.strip("/"), relative] if part
        )

        try:
            s3.head_object(Bucket=args.bucket, Key=key)
            logging.info("SKIP s3://%s/%s already exists", args.bucket, key)
            skipped += 1
            continue
        except ClientError as exc:
            status = exc.response.get("ResponseMetadata", {}).get(
                "HTTPStatusCode"
            )
            code = exc.response.get("Error", {}).get("Code", "")
            if status != 404 and code not in ("404", "NoSuchKey", "NotFound"):
                logging.error("Cannot check s3://%s/%s: %s",
                              args.bucket, key, exc)
                failed += 1
                continue
        except BotoCoreError as exc:
            logging.error("AWS error checking %s: %s", key, exc)
            failed += 1
            continue

        extra_args = {}
        if args.kms_key_id:
            extra_args = {
                "ServerSideEncryption": "aws:kms",
                "SSEKMSKeyId": args.kms_key_id,
            }

        try:
            s3.upload_file(
                str(path),
                args.bucket,
                key,
                ExtraArgs=extra_args if extra_args else None,
            )
            logging.info("UPLOAD s3://%s/%s", args.bucket, key)
            uploaded += 1
        except (ClientError, BotoCoreError, OSError) as exc:
            logging.error("UPLOAD FAILED %s: %s", key, exc)
            failed += 1

    logging.info(
        "SUMMARY uploaded=%d skipped=%d failed=%d",
        uploaded, skipped, failed
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
