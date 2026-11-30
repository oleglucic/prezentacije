#!/usr/bin/env bash
# Šifruje src/ u site/. Lozinka iz promenljive PREZ_LOZINKA (ne čuva se nigde).
set -euo pipefail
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
echo "Šifrovano: $(find site -name '*.html' | wc -l) fajlova"
