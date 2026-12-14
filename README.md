# WDQP — پیش‌بینی نقص جوش تجهیزات تحت فشار

کنسول فول‌استک سامانهٔ پیشنهادی برای شرکت توسعه صنایع نفت و گاز سرو. چهار ماژول نامهٔ اعلام آمادگی در یک سرویس و یک رابط عملیاتی کنار هم کار می‌کنند:

1. پیش‌بینی احتمال نقص هر درز جوش
2. بهینه‌سازی پارامتر جوشکاری نسبت به دستورالعمل ثابت
3. تحلیل علل ریشه‌ای نقص‌های تکراری
4. اولویت‌بندی آزمون غیرمخرب با بودجهٔ محدود

این نسخه اعتبارسنجی سطح آمادگی فناوری ۵ است: کارگاه مرتبط شبیه‌سازی‌شده، نه بایگانی تولید سرو. آستانه‌ها در `wdqp/protocol.py` ثبت شده‌اند و نتیجهٔ اجرا در `docs/TRL5-EVIDENCE.md` می‌آید.

## اجرا

```powershell
pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
python -m uvicorn wdqp.api:app --host 127.0.0.1 --port 8765
```

در پنجرهٔ دیگر:

```powershell
cd frontend
npm install
node .\node_modules\vite\bin\vite.js --host 127.0.0.1 --port 5173
```

`npm run dev` روی این مسیر به‌خاطر نویسهٔ `&` در نام پوشه، میانبر cmd ویت را می‌شکند. دستور `node` بالا همان کار را می‌کند.

رابط: http://127.0.0.1:5173

حساب‌های آزمایشی: `inspector / sarv-qc` ، `manager / sarv-prod` ، `engineer / sarv-weld`.

اولین بالا آمدن سرویس مدل را آموزش می‌دهد و در `data/` ذخیره می‌کند. اجرای دوباره از همان حافظه خوانده می‌شود.

## آزمون

```powershell
$env:PYTHONPATH = (Get-Location).Path
python -m unittest checks.test_wdqp -v
python scripts/run_trl5.py
```

پوشهٔ آزمون `checks` نام دارد چون بستهٔ `tests` در پایتون سراسری این دستگاه اشغال شده است.
