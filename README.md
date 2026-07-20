# xlsx-inspect

Drop files in `input/`, run a script, get results in `output/`.

Companion to [xlsxedit](https://github.com/jonas-kupferschmid/xlsxedit) — see [How Excel stores an `.xlsx` file](https://xlsxedit.jonasruilong.com/docs/excel-structure) for what the unpacked XML means.

## Setup

```bash
pip install -r requirements.txt
```

## Unpack — `.xlsx` → inspectable folders

1. Put `.xlsx` files in `input/`
2. Run:

```bash
python unpack_xlsx.py
```

3. Open the matching folders in `output/` (pretty-printed XML)

## Pack — folders → `.xlsx`

1. Put unpacked workbook folders in `input/` (each must contain `[Content_Types].xml`)
2. Run:

```bash
python pack_xlsx.py
```

3. Find the `.xlsx` files in `output/`

## Layout

```text
xlsx-inspect/
  input/          ← put files / folders here
  output/         ← results appear here
  unpack_xlsx.py
  pack_xlsx.py
```
