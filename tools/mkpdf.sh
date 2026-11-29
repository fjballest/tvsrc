#!/bin/sh
# Build the PDF manuals in doc/ from their Markdown, with a table of contents
# (sections and subsections) after the title.
# Usage, from the tvsrc folder: sh tools/mkpdf.sh [doc/name.md ...]
# Without arguments it rebuilds every doc/*.md that has a PDF next to it.
# Needs pandoc and Chrome ("chrome" on the PATH, or Google Chrome on the Mac).
set -e
cd "$(dirname "$0")/.."
chrome=chrome
command -v $chrome >/dev/null 2>&1 || chrome=google-chrome
command -v $chrome >/dev/null 2>&1 ||
	chrome="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [ $# -eq 0 ]; then
	set --
	for p in doc/*.pdf; do
		[ -f "${p%.pdf}.md" ] && set -- "$@" "${p%.pdf}.md"
	done
fi
tmp=${TMPDIR:-/tmp}
for md in "$@"; do
	d=${md%.md}
	b=$(basename "$d")
	t=$(head -1 "$md" | sed 's/^# *//')
	# the first line (# title) becomes the title, so the table of contents
	# comes right after it and lists the ## and ### headings
	tail -n +2 "$md" | pandoc -f markdown -s --toc --toc-depth=3 \
		--css doc/manual.css --embed-resources --resource-path=doc \
		--metadata title="$t" --metadata toc-title="Contents" \
		-o "$tmp/$b.html"
	"$chrome" --headless --no-pdf-header-footer \
		--print-to-pdf="$d.pdf" "$tmp/$b.html" 2>/dev/null
	echo "$d.pdf"
done
