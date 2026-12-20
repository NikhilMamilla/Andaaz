# Andaaz deploy. No `sam build` needed: the Lambdas use only boto3 (in the runtime), so SAM packages backend/src directly.
# Turn CloudFront on once the AWS account is verified: make deploy OVERRIDES="EnableCdn=true"
STACK ?= andaaz
REGION ?= ap-south-1
out = $(shell aws cloudformation describe-stacks --stack-name $(STACK) --region $(REGION) --query "Stacks[0].Outputs[?OutputKey=='$(1)'].OutputValue" --output text)

.PHONY: deploy deploy-web test outputs

deploy:
	sam validate --lint -t template.yaml
	sam deploy -t template.yaml $(if $(OVERRIDES),--parameter-overrides $(OVERRIDES))

deploy-web: # invalidation runs only when CloudFront is enabled
	aws s3 sync ../frontend/dist s3://$(call out,WebBucketName) --delete
	if [ -n "$(call out,DistributionId)" ] && [ "$(call out,DistributionId)" != "None" ]; then aws cloudfront create-invalidation --distribution-id $(call out,DistributionId) --paths "/*"; fi

test:
	cd ../backend && python -m pytest -q

outputs:
	aws cloudformation describe-stacks --stack-name $(STACK) --region $(REGION) --query "Stacks[0].Outputs" --output table
