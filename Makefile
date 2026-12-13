PYTHON ?= python3
VENV := venv

.PHONY: all venv clean

# Default target: rebuild venv from scratch
all:
	$(MAKE) clean
	$(MAKE) venv

venv: $(VENV)/bin/activate

$(VENV)/bin/activate: requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt
	touch $(VENV)/bin/activate

clean:
	rm -rf $(VENV)
