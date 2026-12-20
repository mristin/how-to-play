# Build all slide decks with `make`, assemble the download site with `make site`.
# For every lecture two PDFs are built: main.pdf (slides with animation
# steps, for presenting) and handout.pdf (one page per slide, for reading).
LATEXMK ?= latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error
SOURCES  := $(sort $(wildcard */lecture-*/main.tex))
SLIDES   := $(SOURCES:.tex=.pdf)
HANDOUTS := $(patsubst %/main.tex,%/handout.pdf,$(SOURCES))
COMMON   := $(wildcard */common/*.tex)

.PHONY: all check site clean

all: $(SLIDES) $(HANDOUTS)

%/main.pdf: %/main.tex $(COMMON)
	$(LATEXMK) -cd $<

%/handout.pdf: %/main.tex $(COMMON)
	$(LATEXMK) -cd -jobname=handout \
	  -usepretex='\PassOptionsToClass{handout}{beamer}' $<

check:
	python3 scripts/check_lecture.py $(SOURCES)

site: all
	python3 scripts/build_site.py _site

clean:
	for f in $(SOURCES); do latexmk -C -cd $$f; latexmk -C -cd -jobname=handout $$f; done
	rm -rf _site
