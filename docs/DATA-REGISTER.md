# CatalystMind AI — dataset and source register

**Last reviewed:** 2026-12-19  
**Policy:** This register distinguishes downloaded/ingested data from candidate sources. A source is not marked ingested until its files, license, checksum and row-level provenance are committed.

| Source | Data type | Intended use | Limitations | Status in this repository |
|---|---|---|---|---|
| Sarv historian / DCS export | Real operating time series | Modules 1–4, 8–9 | Requires customer authorization, tag dictionary, units and timestamps | Not supplied |
| Sarv LIMS / lab records | Real catalyst and product assays | Modules 2, 3, 5–7 | Requires anonymization and method metadata | Not supplied |
| Sarv manufacturing batch records | Real QC / manufacturing | Module 6 | Requires batch identifiers, certificates and test methods | Not supplied |
| ETH Zurich / Zenodo 11639494 | Experimental + computational catalytic performance data for higher-alcohol synthesis | R&D screening only, with experimental/computational rows kept distinct | Domain-specific; not Sarv data or universal refinery catalyst data | Downloader and dashboard registry implemented; download pending execution on a network-enabled host |
| Science Data Bank 10.57760/sciencedb.27385 | 178 literature-derived experimental records for benzene-to-cyclohexene selective hydrogenation | Reaction-specific conversion/selectivity/yield research | Different reaction chemistry from Sarv use cases; do not transfer targets directly | Downloader and dashboard registry implemented; download pending execution on a network-enabled host |
| Catalysis-Hub / CatApp | Published computational surface-reaction energies and barriers | R&D feature research and literature-linked materials exploration | DFT reaction data; not industrial catalyst run-length, plant telemetry or QC labels | Candidate; not ingested |
| Open Catalyst Project OC20 / OC22 | Computational adsorption / catalyst structure-energy-force data | Materials-level representation learning and R&D exploration | Large computational dataset; domain differs from refinery catalyst lifecycle data | Candidate; not ingested |
| Existing `data/simulation_report.json`, `results/simulation_seeds.json` | Generated simulation outputs | Software tests and simulation demonstration only | Not real measurements; must remain visibly labelled simulated | Present in repository |

## Public source references

- Catalysis-Hub overview and GraphQL access: https://www.catalysis-hub.org/about and https://www.catalysis-hub.org/graphQLConsole
- Catalysis-Hub API documentation: https://docs.catalysis-hub.org/en/latest/topics/index.html
- Open Catalyst Project dataset guide: https://github.com/gasteigerjo/ocp/blob/main/DATASET.md
- OC22 dataset documentation and citation: https://facebookresearch.github.io/fairchem/oc22/

## Ingestion acceptance checklist

- [ ] Source owner and permission confirmed.
- [ ] License / terms recorded and compatible with intended use.
- [ ] Original file preserved without modification.
- [ ] SHA-256 checksum recorded.
- [ ] Download timestamp and source URL recorded.
- [ ] Schema, units, missingness, duplicates and outliers profiled.
- [ ] Data dictionary and transformation script committed.
- [ ] Train/validation/test split prevents leakage (group/time split as appropriate).
- [ ] Dashboard labels source type and last successful refresh.
- [ ] Dataset use is limited to the validated domain.

## Honest data status

No real Sarv operational, laboratory or production dataset has been supplied. Public research data have been downloaded and validated as described below; the existing plant-facing model evidence remains simulation-only.


## New public-dataset dashboard integration (2026-12-19)

The repository now includes `cmai/public_datasets.py`, authenticated API routes `GET /api/datasets` and `POST /api/datasets/refresh`, and the frontend page «داده‌های مرجع کاتالیست». The refresh action downloads the two Excel workbooks to `data/public_datasets/`, checks the Zenodo MD5 where published, inspects workbook sheets and row counts, and records the refresh timestamp and checksum in a local registry.

**Execution status:** Code is committed, but the downloads have not yet been executed in this environment. The current execution container could not resolve external DNS. The dashboard will show «هنوز دانلود نشده» until the refresh action succeeds on a host with outbound HTTPS access. No model training or performance claims have been made from these datasets.


## Research-only model development (2026-12-19)

- `scripts/profile_public_datasets.py` profiles workbook schemas, missingness and exact duplicate rows. ETH sheets use two header rows; the profiler now excludes both and preserves a preview for manual header mapping.
- `scripts/train_benzene_cyclohexene_models.py` evaluates conversion, selectivity and yield independently on the benzene-to-cyclohexene literature dataset. It removes exact duplicate records and uses GroupKFold by the six source-reference groups to reduce leakage.
- Candidate algorithms: median baseline, Extra Trees and Random Forest. A predictive model is retained only if it improves pooled grouped-CV RMSE by at least 5%, beats the baseline in at least 3 of 5 folds, and has positive pooled R².
- These models are reaction-specific research assets. They are not imported into the existing CatalystMind industrial/simulation pipeline and are not validated for Sarv catalysts.
- ETH higher-alcohol data are not yet modeled because the workbook has multi-level headers and experimental/computational provenance that require manual mapping and separation.


## Grouped cross-validation results (research-only)

**Benzene → cyclohexene (170 unique records; 6 reference groups):**
- Conversion: Extra Trees accepted. Grouped out-of-reference MAE = 10.926 percentage points, RMSE = 15.162 percentage points, R² = 0.630; pooled RMSE improvement over median baseline = 48.33%, and lower RMSE in all 5 folds.
- Selectivity: no predictive model accepted. Best candidate improved pooled RMSE by only 0.18% and beat the baseline in 2/5 folds.
- Yield: no predictive model accepted. Best candidate was 1.38% worse in pooled RMSE than the baseline.
- Only `models/public_research/benzene_cyclohexene/conversion.joblib` is retained.

**ETH higher-alcohol synthesis (135 complete measured rows; 5 campaign-sheet groups):**
- Target: measured STYHA (mg/(h*gcat)); inputs: actual XRF composition (Zr, Cu, Co, Fe) and actual reaction conditions (temperature, H2/CO, GHSV). Suggested/predicted fields and acquisition-function fields are excluded.
- Ridge accepted. Grouped out-of-campaign MAE = 112.551 mg/(h*gcat), RMSE = 150.735 mg/(h*gcat), R² = 0.690; pooled RMSE improvement over median baseline = 52.08%, and lower RMSE in all 5 folds.
- Retained artifact: `models/public_research/eth_higher_alcohols/styha.joblib`.

These are internal grouped cross-validation estimates from small public research datasets. They are not external prospective validation, are not validated for Sarv catalysts, and must not be interpreted as plant performance guarantees. Sarv operational integration remains blocked pending authorized plant data and domain-specific validation.


## تکمیل نقشه داده برای ۹ ماژول — ۲۰۲۶-۱۲-۱۹

این بخش وضعیت جاری را روشن می‌کند؛ «شناسایی منبع» به معنی دانلود، پاک‌سازی، آموزش یا اعتبارسنجی آن نیست.

| ماژول | داده/منبع واقعی مرتبط شناسایی‌شده | وضعیت جانمایی در مخزن | شکاف باقی‌مانده |
|---|---|---|---|
| ۱. دوقلوی دیجیتال | CatTestHub: بیش از ۲۵۰ داده آزمایشی، ۲۴ کاتالیست و ۳ واکنش، همراه اطلاعات مواد و شرایط واکنش | فقط منبع بنچمارک؛ ingest نشده | داده هم‌زمان کاتالیست/خوراک/راکتور/خروجی برای دامنه هدف و اعتبارسنجی کور |
| ۲. پیش‌بینی عملکرد | ETH higher-alcohols و benzene→cyclohexene | هر دو فایل و مدل‌های پژوهشی در مخزن؛ دامنه واکنش محدود | داده آزمایشگاهی و عملیاتی کاتالیست‌های سرو؛ انتقال دامنه تأیید نشده |
| ۳. غیرفعال‌شدن و RUL | داده زمان‌مند آزمایش سنتز متانول در راکتور Berty؛ گزارش داده‌های long-time-on-stream | منبع شناسایی شده؛ ingest و ممیزی نشده | تاریخچه چندچرخه‌ای و طولانی از خانواده کاتالیست هدف، تعویض/احیا و برچسب RUL |
| ۴. بهینه‌سازی | مجموعه پژوهشی WGS با ۸٬۷۱۵ رکورد گزارش‌شده در مقاله ۲۰۲۶ | منبع شناسایی شده؛ فایل خام/مجوز هنوز بررسی نشده | قیود مصوب فرایند، انرژی/خوراک/محصول و آزمون replay یا shadow روی داده هدف |
| ۵. تحقیق و توسعه | ETH higher-alcohols؛ ۱۳۵ ردیف اندازه‌گیری‌شده و مدل Ridge پژوهشی | فایل و مدل پژوهشی در مخزن | داده طراحی آزمایش و نتایج آزمایشگاهی واقعی سرو؛ اعتبارسنجی prospective |
| ۶. کنترل کیفیت ساخت | RWGS XRD و SEM-EDS؛ داده مشخصه‌یابی Pd شامل BET/TGA/XPS/SEM/TEM | فایل‌های XRD، SEM-EDS و پروتکل RWGS در `data/public_datasets/rwgs_characterization/` دریافت و با MD5 اعتبارسنجی شده‌اند؛ مجوز CC-BY-4.0 | داده بچ تولیدی با برچسب قبول/رد و اندازه‌گیری‌های QC و آزمون مستقل بچ |
| ۷. احیا و جایگزینی | مطالعه آزمایشگاهی SCR؛ NOx و ترکیب اکسیدی کاتالیست تازه/غیرفعال/احیاشده | جدول‌های ۲ و ۳ مقاله در `data/public_datasets/scr_regeneration_case_study.csv` ساختاریافته شده‌اند؛ منشأ و محدودیت غیرتجاری در README ثبت شده | سوابق واقعی هزینه، توقف، احیا و بازیابی فعالیت کاتالیست هدف |
| ۸. پایش واحد مشتری | منبع عمومی نمی‌تواند جایگزین تله‌متری زنده مشتری شود | هیچ Historian/DCS/LIMS متصل نیست | داده مجاز مشتری، فرهنگ تگ، timestamp و آزمون read-only در محیط مرتبط |
| ۹. هوشمندی فنی و اقتصادی | داده عمومی قابل تطبیق با ساختار هزینه واقعی سرو احراز نشد | محاسبات فعلی صرفاً شاخص شبیه‌سازی‌اند | داده مالی/تولیدی واقعی و تأیید واحد مالی و فرایند |

### منابع جدید شناسایی‌شده

- CatTestHub، بنچمارک آزمایشی کاتالیز ناهمگن: https://www.sciencedirect.com/science/article/pii/S0021951724006158
- داده زمان‌مند سنتز متانول در راکتور Berty: https://b2find.eudat.eu/dataset/3bf1f6b9-856f-54b0-b7ec-627a04fde32e
- مجموعه داده WGS با ۸٬۷۱۵ رکورد گزارش‌شده: https://www.sciencedirect.com/science/article/pii/S1226086X2600345X
- مشخصه‌یابی کاتالیست‌های RWGS: https://zenodo.org/records/13474908
- مشخصه‌یابی کاتالیست Pd/کربن فعال: https://data.mendeley.com/datasets/v38nbb9rtp/3
- داده fresh/spent/regenerated و تحلیل XRF/BET در احیای کاتالیست: https://pmc.ncbi.nlm.nih.gov/articles/PMC7301543/
- داده‌های زمان‌روی‌جریان و گذراهای کاتالیز: https://www.sciencedirect.com/science/article/abs/pii/S0021951725000405

**قاعده بلوغ:** در تاریخ این ثبت، هیچ‌یک از ۹ ماژول شواهد کامل TRL 5 ندارد. وجود داده عمومی یا مدل پژوهشی به‌تنهایی کافی نیست. ماژول‌های ۲ و ۵ داده و مدل پژوهشی ingestشده دارند؛ ماژول ۶ داده مشخصه‌یابی واقعی RWGS را دریافت کرده است، اما این داده‌ها برچسب‌های کنترل کیفیت بچ تولیدی ندارند. ماژول ۷ یک جدول موردی واقعی SCR را به CSV تبدیل کرده است؛ نمونه کوچک و مجوز منبع محدود به استفاده غیرتجاری است. منابع دیگر هنوز فقط شناسایی شده‌اند، مگر آنکه وضعیت ingest در این سند صریحاً تغییر کند. ماژول‌های ۸ و ۹ به داده مشتری/مالی واقعی نیاز دارند و با دیتاست عمومی قابل جایگزینی نیستند.
