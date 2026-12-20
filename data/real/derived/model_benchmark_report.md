# گزارش مقایسه مدل‌ها — CatalystMind

این گزارش پژوهشی است و مجوز کنترل یا توصیه عملیاتی نیست.

## پیش‌بینی STY

| مدل | MAE | RMSE | R² |
|---|---:|---:|---:|
| ExtraTrees | 87.2332 | 163.6311 | 0.5015 |
| RandomForest | 73.0485 | 105.8638 | 0.7913 |
| RandomForest_sqrt | 78.6682 | 112.4611 | 0.7645 |

مدل منتخب: **RandomForest** بر اساس کمترین MAE در holdout گروهی DOI.

## پایش TEP

| مدل | Accuracy | Balanced accuracy | Macro-F1 |
|---|---:|---:|---:|
| ExtraTrees_balanced | 0.7094 | 0.4653 | 0.2326 |
| RandomForest_balanced | 0.7019 | 0.4582 | 0.2114 |

مدل منتخب: **ExtraTrees_balanced** بر اساس Macro-F1 و سپس Balanced accuracy در split زمانی.

محدودیت: benchmark TEP ناقص و شبیه‌سازی‌شده است؛ هیچ اعتبارسنجی روی واحد سرو انجام نشده است.