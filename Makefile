PY ?= python3
CXX ?= g++
SOLVER = font/solver

all: font
font:                 ## build the font and copy it into the site
	cd font && $(PY) build.py Four 21 && cp Four.woff2 ../docs/
	$(PY) tools/stamp.py
$(SOLVER)/%: $(SOLVER)/%.cpp $(SOLVER)/eng.h $(SOLVER)/c4.h
	$(CXX) -std=c++17 -O3 $< -o $@
test: font $(SOLVER)/ref          ## 300 games against the reference engine
	cd font && $(PY) check.py Four.ttf 300
strength: $(SOLVER)/match         ## how it does against search opponents
	cd $(SOLVER) && ./match ../table.txt 300
figure: $(SOLVER)/explain         ## redraw the 49 boards on the page
	$(PY) tools/draw_boards.py
serve:
	$(PY) -m http.server -d docs 8000
.PHONY: all font test strength figure serve
