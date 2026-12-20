# JSON to Table · من JSON لجدول في سطر

بياخد JSON (object أو list من objects) ويطلّعه جدول Markdown أو CSV: بيفلطح المفاتيح المتداخلة بنقطة، بياخد اتحاد كل الأعمدة، والناقص بيتساب فاضي.

## التشغيل
```bash
python3 -m json_table.cli data.json
python3 -m json_table.cli data.json --format csv --out data.csv
```

## الاختبارات
```bash
python3 -m unittest discover -s tests -v
```
١٢ اختبار.

## الترخيص
MIT
