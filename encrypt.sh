#!/usr/bin/env bash
# Šifruje src/ u site/ i dodaje biblioteke (lib/) koje nisu tajne.
# Lozinka iz promenljive PREZ_LOZINKA (ne čuva se nigde).
set -euo pipefail
cd "$(dirname "$0")"
: "${PREZ_LOZINKA:?Postavi PREZ_LOZINKA}"
rm -rf site
(cd src && npx staticrypt . -r -d ../site -p "$PREZ_LOZINKA" --short --remember 60 -c ../.staticrypt.json \
  -t ../lock_template.html \
  --template-title "Prezentacije" \
  --template-instructions "Zaključano. Unesi lozinku da otvoriš prezentacije." \
  --template-placeholder "Lozinka" --template-button "Otključaj" \
  --template-remember "Zapamti me na ovom uređaju" --template-error "Pogrešna lozinka, probaj ponovo." \
  --template-toggle-show "Prikaži" --template-toggle-hide "Sakrij" >/dev/null)
if [ -d site/src ]; then mv site/src/* site/ && rmdir site/src; fi
if [ -d lib ]; then cp -r lib site/lib; fi
echo "Šifrovano: $(find site -name '*.html' | wc -l) stranica"
