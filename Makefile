# Lark build helpers. Run these on Debian 13 or a Debian container.

.PHONY: iso docker validate art clean

iso:
	sudo ./build.sh

docker:
	docker build -t lark-build .
	docker run --privileged --rm -v "$(CURDIR)/out:/build/out" lark-build

validate:
	python3 tools/validate.py

art:
	python3 tools/make-artwork.py

clean:
	sudo lb clean --purge || true
	rm -rf out
