.PHONY: setup shots capture compose test draft

DIR ?= example/demo

setup: ## install Playwright and its browser
	pnpm install
	pnpm exec playwright install chromium

shots: capture compose ## take the screenshots, then draw and join them: make shots DIR=<folder> [ONLY=<name>,<name>]

capture:
	node capture.mjs "$(DIR)" $(ONLY)

compose:
	python3 compose.py "$(DIR)" $(ONLY)

test: ## unit tests, then the demo from start to end
	python3 -m unittest -q test_compose test_upload
	node --test
	$(MAKE) shots DIR=example/demo

draft: ## draft shots.config.mjs from the pages a Next.js branch changed: make draft DIR=<folder> REPO=<repo> [BASE=main]
	node draft.mjs "$(DIR)" "$(REPO)" $(or $(BASE),main)
