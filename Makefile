SHELL := /bin/bash
.DEFAULT_GOAL := help
.PHONY: local-report test-grafana test-backup-alert test-gateway-alert
ROOT := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))

.PHONY: help setup doctor test-local lint-shell format lint validate test test-app test-monitoring local-up local-down local-status local-health local-logs local-test local-backup local-restore-test local-failover-test security-scan terraform-validate azure-preflight azure-plan azure-inventory azure-deallocate azure-cleanup docs fault-test
help: ## Show local development commands
	@printf '%s\n' 'AzureCloudOps: local default; cloud mutations blocked' '  setup / doctor / test-local  Development tools and smoke checks' '  format / lint / validate / test / docs  Repository checks' '  local-up / local-down / local-status / local-health / local-logs' '  local-test / local-failover-test / local-backup / local-restore-test / fault-test' '  terraform-validate / security-scan' '  azure-preflight / azure-plan / azure-inventory / azure-deallocate / azure-cleanup'

setup: ## Install missing development dependencies
	@bash "$(ROOT)scripts/setup-environment.sh"

doctor: ## Validate the development environment
	@bash "$(ROOT)scripts/check-environment.sh"

test-local: ## Exercise tools without Azure authentication or provisioning
	@bash "$(ROOT)scripts/test-local-environment.sh"

lint-shell: ## Validate every maintained shell script
	@command -v shellcheck >/dev/null || { echo 'FAIL ShellCheck is missing'; exit 1; }
	@for script in "$(ROOT)"scripts/*.sh; do bash -n "$$script" || exit; done
	@cd "$(ROOT)" && shellcheck -x scripts/*.sh
	@echo 'PASS Bash syntax and ShellCheck'

format:
	@terraform -chdir="$(ROOT)infrastructure" fmt -recursive

lint: lint-shell
	@python3 "$(ROOT)scripts/repository-check.py"
	@bash "$(ROOT)scripts/validate-yaml.sh"
	@python3 -c 'import ast,pathlib; files=list(pathlib.Path("scripts").glob("*.py"))+list(pathlib.Path("tests").rglob("*.py"))+list(pathlib.Path("applications").glob("*/app.py")); [ast.parse(p.read_text()) for p in files]; print("PASS Python syntax")'

validate: terraform-validate
	@bash "$(ROOT)scripts/validate-ansible.sh"
	@python3 "$(ROOT)scripts/lab.py" config

test:
	@python3 -m unittest discover -s "$(ROOT)tests/unit" -v
test-app:
	@python3 "$(ROOT)scripts/test-application.py"
test-monitoring:
	@python3 "$(ROOT)scripts/monitoring-test.py"
test-grafana:
	@python3 "$(ROOT)scripts/grafana-test.py"
test-backup-alert:
	@python3 "$(ROOT)scripts/backup-alert-test.py"
test-gateway-alert:
	@python3 "$(ROOT)scripts/gateway-alert-test.py"

local-up:
	@python3 "$(ROOT)scripts/lab.py" up
local-down:
	@python3 "$(ROOT)scripts/lab.py" down
local-status:
	@python3 "$(ROOT)scripts/lab.py" status
local-report:
	@python3 "$(ROOT)scripts/operations-report.py"
local-health:
	@python3 "$(ROOT)scripts/lab.py" health
local-logs:
	@python3 "$(ROOT)scripts/lab.py" logs
local-test:
	@python3 "$(ROOT)scripts/lab.py" test
local-backup:
	@python3 "$(ROOT)scripts/lab.py" backup
local-restore-test:
	@python3 "$(ROOT)scripts/lab.py" restore-test
local-failover-test:
	@python3 "$(ROOT)scripts/lab.py" failover
fault-test:
	@python3 "$(ROOT)scripts/fault-tests.py"
security-scan:
	@python3 "$(ROOT)scripts/security-scan.py"
terraform-validate:
	@bash "$(ROOT)scripts/terraform-validate.sh"
azure-preflight:
	@python3 "$(ROOT)scripts/azure-operations.py" preflight
azure-plan:
	@python3 "$(ROOT)scripts/azure-operations.py" plan
azure-inventory:
	@python3 "$(ROOT)scripts/azure-operations.py" inventory
azure-deallocate:
	@python3 "$(ROOT)scripts/azure-operations.py" deallocate
azure-cleanup:
	@python3 "$(ROOT)scripts/azure-operations.py" cleanup
docs:
	@python3 "$(ROOT)scripts/repository-check.py"
