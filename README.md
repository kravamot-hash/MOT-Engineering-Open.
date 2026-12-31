# MOT Engineering Open

An early-stage, independent open-source geometry comparison utility for structural engineering workflows. It compares two already aligned lists of 3D member centerlines offline, in millimeters, using stable member IDs.

## What it does
- Reports missing and unexpected members in both directions.
- Detects endpoint and length discrepancies, allowing reversed endpoints.
- Rejects duplicate IDs, invalid coordinates, zero-length members and invalid units.
- Produces a machine-readable JSON report; uses only the Python standard library.

## Quick start (Python 3.9+)
```sh
python geometry_check.py examples/reference.json examples/candidate.json --tolerance-mm 1
python -m unittest discover -s tests -v
```

The synthetic example intentionally returns missing B2, unexpected B3 and changed B1. Exit codes: 0 = match; 1 = discrepancy; 2 = invalid input. Inputs must use the same coordinate system and stable IDs:
```json
{"unit":"mm","members":[{"id":"B1","start":[0,0,0],"end":[1000,0,0]}]}
```

## Limitations
This prototype is not a structural design or safety verification tool. It does not parse PDF/DXF, infer identities, align coordinate systems or validate cross sections. Equal empty sets do not prove completeness. Human engineering verification is required. The main MOT Engineering application is not included; this module is newly written and is not yet integrated with it.

## Contributing
Issues and pull requests with minimal synthetic examples are welcome. Never upload confidential corporate drawings or personal data. Add a regression test for bug fixes.

## Русский
Независимый открытый прототип двусторонней сверки геометрии стержневых элементов. Сравнивает списки элементов по заранее согласованным ID, проверяет координаты концов и длину в миллиметрах, выявляет отсутствующие и лишние элементы. Работает автономно, без внешних библиотек. Пока не читает PDF/DXF и не заменяет инженерную проверку. Примеры полностью синтетические.

License: MIT.
