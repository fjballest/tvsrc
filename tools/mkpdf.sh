#!/bin/sh
# Build the PDF manuals in doc/ from their Markdown with pandoc and WeasyPrint:
# a table of contents after the title and PDF bookmarks from the headings.
# Usage, from the tvsrc folder: sh tools/mkpdf.sh [doc/name.md ...]
# Without arguments it rebuilds every doc/*.md that has a PDF next to it.
# Needs pandoc and weasyprint (MacPorts: port install pandoc py-weasyprint).
set -e
cd "$(dirname "$0")/.."
# MacPorts may install it as weasyprint-3.NN only
wp=$(command -v weasyprint 2>/dev/null ||
	ls /opt/local/bin/weasyprint* 2>/dev/null | sort | tail -1)
[ -n "$wp" ] || { echo "mkpdf: weasyprint not found" >&2; exit 1; }
if [ $# -eq 0 ]; then
	for p in doc/*.pdf; do
		[ -f "${p%.pdf}.md" ] && set -- "$@" "${p%.pdf}.md"
	done
fi
for md in "$@"; do
	d=${md%.md}
	# the first line (# title) becomes the title (a "% title" block, not a
	# command line argument, which pandoc reads in the locale's encoding),
	# so the table of contents comes right after it and lists ## and ###
	{ head -1 "$md" | sed 's/^# */% /'; echo; tail -n +2 "$md"; } |
	pandoc -f markdown -s --toc --toc-depth=3 \
		--css doc/manual.css --resource-path=doc \
		--pdf-engine="$wp" --pdf-engine-opt=-q -o "$d.pdf"
	echo "$d.pdf"
done
