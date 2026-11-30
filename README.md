# Prezentacije

Školske prezentacije, zaštićene lozinkom. U repou su samo šifrovani fajlovi (AES, StatiCrypt): bez lozinke sadržaj nije čitljiv. Nešifrovani originali (`src/`, `presentations.json`) nikad ne ulaze u repo.

## Dodavanje prezentacije

```
python3 dodaj.py IZVOR --naslov "Naslov" --predmet Hemija --datum 2026-12-01 --autori "Ime Prezime, ..."
PREZ_LOZINKA='...' ./encrypt.sh
```

IZVOR: `.pdf`, `.pptx`/`.ppt`/`.odp` (pretvara se u PDF, original se može preuzeti), link na Google Slides, ili folder Claude Slides prezentacije (`--slike` za folder sa slikama).

Potrebno: Python 3 (Pillow), Node (`npm i staticrypt@3 pdfjs-dist@4`), LibreOffice za PowerPoint, poppler (`pdfinfo`).

© 2026 Oleg Lučić i koautori navedeni uz svaku prezentaciju. Sva prava zadržana. Sadržaj nije dozvoljeno kopirati, menjati ni objavljivati bez dozvole autora. Slike pripadaju svojim autorima.
