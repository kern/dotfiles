.PHONY: install
install:
	./install.sh

.PHONY: install/devbox
install/devbox:
	./install.sh --devbox

.PHONY: install/apps
install/apps:
	./scripts/menubar-apps.sh
