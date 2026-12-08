# S3 Bucket Provisioner

## 1. Overview

Build a standalone Python 3.11+ CLI script (`provision_s3.py`) using `boto3` to provision **1 Amazon S3 bucket** named `testbucket123` in `us-east-1`. If the bucket `testbucket123` already exists, cancel the process cleanly without creating or modifying any resources. There is no web UI, API server, or database.

## 2. CLI Interface & Output Format

- **Parser**: Use Python `argparse` with description `"Provision the S3 bucket testbucket123 in us-east-1."` (`-h` / `--help` enabled via `argparse`).
- **Command**: `python provision_s3.py` (no additional flags or subcommands).
- **Standard Output (`stdout`)**: Print a single formatted JSON object on completion with keys:
  - `action`: `"created"` or `"cancelled"`
  - `bucket_name`: `"testbucket123"`
  - `region`: `"us-east-1"`
  - `message`: concise status description
- **Error Output (`stderr`)**: On unexpected errors or missing credentials, print human-readable, redacted error details to `stderr` and exit with status code `1`.

## 3. AWS Authentication

- Create the S3 client in region `us-east-1` using the standard `boto3` credential chain (environment variables `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, optional `AWS_SESSION_TOKEN`, shared AWS profile, or IAM role).
- Never hardcode AWS credentials in source code, and never log or print credential values or session tokens.
- If `NoCredentialsError` occurs when invoking AWS APIs, print a clear error message to `stderr` and exit with status code `1`.

## 4. S3 Bucket Provisioning & Cancellation Rules

- **Bucket Name**: `testbucket123`
- **Region**: `us-east-1`
- **Step 1 — Existence Check (`HeadBucket`)**:
  - Call `s3.head_bucket(Bucket="testbucket123")`.
  - If `head_bucket` succeeds (`HTTP 200`), or raises `ClientError` with HTTP status `403` (owned by another account) or `301` (exists in another region): cancel the process immediately without calling `create_bucket`, print JSON to `stdout` (`action="cancelled"`, `bucket_name="testbucket123"`, `region="us-east-1"`, `message="Bucket testbucket123 already exists; process cancelled."`), and exit with status code `0`.
  - Only if `head_bucket` raises `ClientError` with HTTP status `404` (`NotFound` / `NoSuchBucket`): proceed to Step 2.
  - If `head_bucket` raises any other `ClientError` or `BotoCoreError`: print the error to `stderr` and exit with status code `1`.
- **Step 2 — Bucket Creation (`CreateBucket`)**:
  - Call `s3.create_bucket(Bucket="testbucket123")`, omitting `CreateBucketConfiguration` as required by the S3 API for `us-east-1`.
  - Rely on AWS S3 account/bucket default Block Public Access and default SSE-S3 (`AES256`) encryption without making separate post-creation configuration API calls.
  - If `create_bucket` raises `ClientError` with error code `BucketAlreadyOwnedByYou` or `BucketAlreadyExists`: cancel cleanly by printing JSON to `stdout` (`action="cancelled"`, `bucket_name="testbucket123"`, `region="us-east-1"`, `message="Bucket testbucket123 already exists; process cancelled."`) and exit with status code `0`.
  - On success: print JSON to `stdout` (`action="created"`, `bucket_name="testbucket123"`, `region="us-east-1"`, `message="Bucket testbucket123 created successfully."`) and exit with status code `0`.

## 5. Non-Functional Requirements

- **Retries & Timeouts**: Configure the `boto3` S3 client with `botocore.config.Config(retries={"max_attempts": 3, "mode": "standard"}, connect_timeout=10, read_timeout=30)`.
- **Error Handling**: Catch `NoCredentialsError`, `ClientError`, and `BotoCoreError`, print redacted error details to `stderr`, and exit with status code `1`.
- **Least-Privilege IAM Permissions**: Require only `s3:ListBucket` (for `HeadBucket`) and `s3:CreateBucket` scoped to `arn:aws:s3:::testbucket123`.
- **Scope Boundary**: Provision only S3 bucket `testbucket123` (or cancel if it exists); do not delete buckets, upload objects, or provision EC2, DynamoDB, or IAM resources.
