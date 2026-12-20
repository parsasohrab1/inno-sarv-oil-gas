# منابع داده پژوهشی CatalystMind

آخرین ممیزی: 2026-12-19

این منابع داده پژوهشی عمومی هستند و جایگزین داده عملیاتی سرو نیستند. مجوز و حق بازتوزیع هر فایل باید جداگانه رعایت شود.

| منبع | DOI / URL | فایل محلی | تعداد قابل استفاده | ماژول‌ها | وضعیت / محدودیت |
|---|---|---|---:|---|---|
| TheMeCat | https://doi.org/10.5281/zenodo.17085762 | TheMeCat_v1.csv | 779 | twin, performance, optimize, rnd | CC BY 4.0؛ داده ترکیب، خواص و عملکرد CO2-to-methanol |
| MSR-CSM | https://doi.org/10.5281/zenodo.16569478 | msr_csm_results.csv و msr_csm_longterm.dat | حدود 4,828 در بارگذار پژوهشی | performance, deactivation, twin | CC BY 4.0؛ منحنی طولی و نقاط آزمایش؛ خانواده واکنش مستقل |
| Ni-methanation | https://doi.org/10.5281/zenodo.20543348 | ni_methanation_fig4.csv و ni_methanation_fig5.csv | 5,028 | performance, deactivation, plants | CC BY 4.0؛ داده متاناسیون CO2 روی نیکل؛ تعمیم به واکنش دیگر نیازمند اعتبارسنجی |
| Pd-CeO2-TOS | https://doi.org/10.4121/f61835a1-eb88-4c77-9f4a-300fd75604e5 | data/real/sources/pd_ceo2_tos/ | 3,677 | deactivation, plants | CC BY 4.0؛ سری زمانی تبدیل در شرایط آزمایشگاهی |
| Methanol ML curated | https://doi.org/10.5281/zenodo.6475435 | Curated data_1234 datapoints.xlsx | 1,234 | performance, optimize, rnd, quality | CC BY 4.0؛ تعداد واقعی فایل 1,234 است، نه ادعای 1,425 در توصیف مقاله؛ شامل ترکیب، کلسیناسیون، BET و STY |
| DME Berty-type | https://doi.org/10.14279/depositonce-26843 | فایل اصلی CSV، workbook، 4 sweep تکمیلی و 3 منحنی تعادل | 231 آزمایش + 27 نقطه تعادل | twin, performance, optimize | CC BY 4.0؛ 181 نقطه اصلی + 50 sweep؛ 29 نقطه از sweepها با منحنی تعادل کنترل شدند و هیچ exceedance مشاهده نشد؛ داده‌ها reconciled هستند و قرائت خام ابزار نیستند |
| Tennessee Eastman partial | https://github.com/anasouzac/new_tep_datasets | tep_python_1year.csv | 27,103 usable rows | plants | شرایط بازتوزیع نیازمند بررسی؛ README تعداد 175,200 را می‌گوید، اما فایل محلی کوتاه‌تر است و فقط زیرمجموعه تلقی می‌شود |
| Regeneration literature | DOIهای ثبت‌شده در regeneration_literature_evidence.csv | data/real/derived/regeneration_literature_evidence.csv | 6 شواهد | regen | جدول شواهد ادبیات، نه دیتاست ML؛ خانواده‌ها و واکنش‌ها ناهمگن‌اند |
| CatCost 1.1.1 | https://catcost.chemcatbio.org/downloads | CatCost_v1-1-1.xlsx و CatCost_v1-1-1.zip | ابزار، نه ردیف آزمایش | economics | 18 شیت، 71,515 سلول و 15,941 فرمول با OOXML inventory شد؛ فرمول‌ها باز‌محاسبه نشده‌اند و هزینه‌ای استخراج نشده است |

## WGS — 8,715 رکورد

مقاله مربوط به 8,715 آزمایش از 172 مطالعه شناسایی شده است:
https://doi.org/10.1016/j.jiec.2026.06.008

در این ممیزی فایل خام 8,715 ردیفی و مجوز بازتوزیع آن دریافت/احراز نشد. بنابراین این تعداد صرفاً توصیف مقاله است و نباید به‌عنوان دیتاست محلی یا داده آموزش‌شده معرفی شود. دریافت مستقیم از نویسندگان/ضمیمه رسمی همچنان لازم است.

## WGS — Chattoraj et al. 2023 (دریافت شد، مجوز نامشخص)

- مقاله: *Preparation of a Water–Gas Shift Database to Evaluate the Performance of Noble Metal Catalysts Using Theory-Guided Machine Learning*، ACS Catalysis 2023، DOI: https://doi.org/10.1021/acscatal.3c04467.
- مخزن کد/داده: https://github.com/jjchat/ML_FOR_WGS2
- فایل محلی: `WGS_dataset_Chattoraj_2023.xlsx`؛ حجم 2,484,244 بایت؛ SHA-256: `760f83bf8ebbbb9c3cfc68b0443e0a6ba2fbcc0f31405ef857aee70db89f2549`.
- ممیزی فایل: 8,908 ردیف داده خام، 101 ستون، 82 شناسه مرجع، بدون ردیف تکراری کامل؛ 97 ویژگی عددی پس از حذف شناسه/منبع/هدف و W/F.
- فیلتر تعادل ترمودینامیکی مطابق کد مخزن اصلی: 8,397 ردیف باقی ماند و 511 ردیف بالاتر از تعادل یا نامعتبر کنار گذاشته شد.
- اعتبارسنجی اولیه: GroupKFold پنج‌بخشی بر اساس Reference؛ Extra Trees بهترین RMSE برابر 25.49 واحد درصد، MAE برابر 20.52 واحد درصد، R² برابر 0.351 و Spearman برابر 0.582.
- **مجوز:** مخزن GitHub فاقد فایل/اعلام مجوز است؛ فایل فقط برای ارزیابی پژوهشی محلی نگهداری می‌شود و بازتوزیع آن مجاز فرض نمی‌شود. نتایج، اعتبارسنجی صنعتی یا سرو نیستند.
- این مجموعه مستقل از WGS 8,715 رکوردی مقاله 2026 است و با داده‌های سنتز متانول، RWGS یا داده عملیاتی سرو ادغام نمی‌شود.

## Berty / Edmond

داده Edmond با DOI https://doi.org/10.17617/3.ANXNFF شناسایی شد، اما API/صفحه دانلود از محیط دستگاه 403 داد. فایل‌های خام Inlet/Outlet و DataInfo هنوز دریافت نشده‌اند. فایل TU Berlin بالا یک مجموعه مستقل Berty-type با داده steady-state بازسازی‌شده است و نباید به‌جای داده خام Edmond معرفی شود.

## قواعد علمی و حاکمیت داده

- هیچ ردیف مصنوعی وارد ارزیابی پژوهشی نشده است.
- گروه‌بندی train/test برای مدل STY و BET بر اساس DOI مطالعه است.
- داده‌های متانول، WGS، DME، MSR، متاناسیون، SCR و HDS بدون اعتبارسنجی انتقال دامنه با هم ادغام نمی‌شوند.
- برای RUL داده‌های run-to-failure با انتهای عمر مشخص لازم است.
- برای مدل احیا داده‌های جفت‌شده fresh/spent/regenerated با شناسه batch و شرایط قبل/بعد لازم است.
- برای کنترل کیفیت کارخانه، داده ساخت و اندازه‌گیری‌های واقعی BET، استحکام، رطوبت، اندازه ذره و تخلخل لازم است.
- برای اقتصاد، قیمت‌های واقعی مواد، انرژی، نیروی انسانی، CapEx، بازده تولید، downtime و هزینه احیا/تعویض سرو لازم است.
- هیچ‌یک از این منابع به‌تنهایی اعتبارسنجی در محیط عملیاتی سرو یا TRL 5 را ثابت نمی‌کند.

## فایل‌های محلی که به مخزن عمومی منتقل نمی‌شوند

- `CatCost_v1-1-1.xlsx`: فایل spreadsheet ابزار CatCost؛ طبق راهنمای رسمی، استفاده داخلی غیرتجاری و بدون بازتوزیع. برای استفاده تجاری مجوز جداگانه لازم است.
- `WGS_dataset_Chattoraj_2023.xlsx`: مخزن منبع فایل داده را عرضه می‌کند اما مجوز بازتوزیع صریح در مخزن اعلام نشده است.
- `tep_python_1year.csv`: مخزن منبع فایل شبیه‌سازی را عرضه می‌کند اما مجوز بازتوزیع صریح برای این نسخه اعلام نشده است.
- `plant_monitoring_tep.joblib` و نسخه فشرده آن، و `wgs_2023_groupcv_predictions.csv`: artifactهای وابسته به داده TEP/WGS بالا؛ در Push عمومی قرار نمی‌گیرند.

فایل‌های بالا در صورت وجود روی دستگاه محلی قابل استفاده‌اند و مسیر آن‌ها در `.gitignore` ثبت شده است. کاتالوگ و نتایج تجمیعی برای شفافیت و بازتولیدپذیری حفظ می‌شوند.