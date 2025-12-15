#
# Copyright 2017 The Openstack-Helm Authors.
#
# Copyright (c) 2025 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#
# It's necessary to set this because some environments don't link sh -> bash.
SHELL := /bin/bash
TASK  := build

EXCLUDES := debian doc docs tests tools logs tmp
CHARTS := $(filter-out $(EXCLUDES), $(patsubst %/.,%,$(wildcard */.)))

.PHONY: $(EXCLUDES) $(CHARTS) init-% lint-% build-% clean

CHART_VERSION ?=

all: $(CHARTS)

$(CHARTS):
	@if [ -d $@ ]; then \
		echo; \
		echo "===== Processing [$@] chart ====="; \
		$(MAKE) $(TASK)-$@; \
	fi

init-%:
	@if [ -f $*/Makefile ]; then $(MAKE) -C $*; fi

lint-%: init-%
	@if [ -d $* ]; then helm lint $*; fi

build-%: lint-%
	if [ -d $* ]; then helm package --version $(CHART_VERSION) $*; fi

clean:
	@echo "Clean all build artifacts"
	rm -f */templates/_partials.tpl */templates/_globals.tpl
	rm -rf */charts */tmpcharts

%:
	@:
