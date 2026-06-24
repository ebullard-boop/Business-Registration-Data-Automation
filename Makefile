# Usage:
#   make build
#   make deploy STACK=ohio-sos-reports BUCKET=my-reports-bucket
#   make invoke  (manual one-off run)

STACK      ?= ohio-sos-business-reports
BUCKET     ?= $(error Set BUCKET=<your-s3-bucket-name>)
PREFIX     ?= ohio-sos/business-reports/
REGION     ?= us-east-1
SAM_BUCKET ?= $(error Set SAM_BUCKET=<sam-artifacts-bucket>)

.PHONY: build deploy invoke

build:
	sam build --use-container

deploy: build
	sam deploy \
	  --stack-name $(STACK) \
	  --s3-bucket $(SAM_BUCKET) \
	  --region $(REGION) \
	  --capabilities CAPABILITY_IAM \
	  --parameter-overrides \
	    S3Bucket=$(BUCKET) \
	    S3Prefix=$(PREFIX) \
	  --no-fail-on-empty-changeset

invoke:
	aws lambda invoke \
	  --function-name ohio-sos-business-reports-scraper \
	  --region $(REGION) \
	  --log-type Tail \
	  --query 'LogResult' \
	  --output text \
	  /tmp/lambda-out.json | base64 --decode
	@cat /tmp/lambda-out.json
