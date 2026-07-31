#!/bin/bash
# Re-download the three developer feeds into ./feeds (run from the pipeline/ folder).
set -e
cd "$(dirname "$0")"
mkdir -p feeds
echo "Aristo…";  curl -sL "https://www.aristodevelopers.com/downloads/AristoDevelopersUnits.xml" -o feeds/aristo.xml  -w "  %{http_code} %{size_download}B\n"
echo "Leptos…";  curl -sL "https://www.leptosestates.com/wp-content/themes/leptos-estates/template-export-xml-keyro.php?country=all" -o feeds/leptos.xml -w "  %{http_code} %{size_download}B\n"
echo "Pafilia…"; curl -sL "https://api.pafilia.com/feed/portfolio" -o feeds/pafilia.json -w "  %{http_code} %{size_download}B\n"
echo "done."
