const MODULES = [
  {
    id: "۱", name: "دوقلوی دیجیتال کاتالیست",
    maturity: "TRL 5 تأیید نشده",
    data: "CatTestHub؛ بیش از ۲۵۰ داده آزمایشی، ۲۴ کاتالیست و ۳ واکنش؛ داده ساختاری و عملکردی",
    source: "https://www.sciencedirect.com/science/article/pii/S0021951724006158",
    placement: "فقط منبع بنچمارک پژوهشی؛ هنوز در مخزن یکپارچه نشده است.",
    gap: "داده هم‌زمان فرمولاسیون، مشخصات خوراک، شرایط راکتور و خروجی واقعی همان کاتالیست؛ آزمون کور در محیط مرتبط."
  },
  {
    id: "۲", name: "پیش‌بینی عملکرد",
    maturity: "TRL 5 تأیید نشده",
    data: "دو مجموعه داده در مخزن: ۱۷۰ رکورد یکتای بنزن→سیکلوهگزن و ۱۳۵ رکورد سنتز الکل‌های بالاتر",
    source: "https://github.com/parsasohrab1/inno-sarv-oil-gas/tree/main/data/public_datasets",
    placement: "داده‌ها و دو مدل پژوهشی مستقل جانمایی شده‌اند؛ مدل‌ها فقط در دامنه واکنش خود معتبرند.",
    gap: "داده آزمایشگاهی/عملیاتی کاتالیست‌های مورد استفاده سرو و اعتبارسنجی مستقل در دامنه هدف."
  },
  {
    id: "۳", name: "غیرفعال‌شدن و عمر باقی‌مانده",
    maturity: "TRL 5 تأیید نشده",
    data: "داده آزمایشگاهی زمان‌مند سنتز متانول در راکتور Berty و مجموعه‌های منتشرشده زمان‌روی‌جریان",
    source: "https://b2find.eudat.eu/dataset/3bf1f6b9-856f-54b0-b7ec-627a04fde32e",
    placement: "منبع واقعی شناسایی شده؛ هنوز دریافت، ممیزی ستون‌های زمانی و آموزش مدل انجام نشده است.",
    gap: "سری زمانی طولانی و چندچرخه‌ای از خانواده کاتالیست هدف؛ تاریخچه احیا/تعویض و آزمون پیش‌بینی آینده‌نگر RUL."
  },
  {
    id: "۴", name: "بهینه‌سازی شرایط عملیاتی",
    maturity: "TRL 5 تأیید نشده",
    data: "مجموعه داده آزمایشی واکنش جابه‌جایی آب-گاز (WGS) با ۸٬۷۱۵ رکورد گزارش‌شده در پژوهش ۲۰۲۶",
    source: "https://www.sciencedirect.com/science/article/pii/S1226086X2600345X",
    placement: "منبع پژوهشی شناسایی شده؛ هنوز داده خام و مجوز بازاستفاده در مخزن بررسی نشده است.",
    gap: "قیود مصوب فرایندی، داده خوراک/محصول/انرژی و replay یا shadow test روی داده واحد هدف؛ بدون فرمان کنترلی."
  },
  {
    id: "۵", name: "اولویت‌بندی تحقیق و توسعه",
    maturity: "TRL 5 تأیید نشده",
    data: "داده ETH سنتز الکل‌های بالاتر؛ ۱۳۵ ردیف اندازه‌گیری‌شده و مدل Ridge پژوهشی",
    source: "https://zenodo.org/records/11639494",
    placement: "داده و مدل در مخزن موجود؛ فقط برای شیمی سنتز الکل‌های بالاتر و نه فرمولاسیون‌های سرو.",
    gap: "داده طراحی آزمایش، فرمولاسیون، شرایط ساخت و نتایج آزمون واقعی سرو؛ آزمون آینده‌نگر برای رتبه‌بندی."
  },
  {
    id: "۶", name: "کنترل کیفیت ساخت",
    maturity: "TRL 5 تأیید نشده",
    data: "داده‌های واقعی مشخصه‌یابی XRD و SEM-EDS کاتالیست‌های RWGS؛ داده‌های BET، TGA، XPS، SEM و TEM برای کاتالیست‌های Pd",
    source: "https://zenodo.org/records/13474908",
    placement: "فایل‌های XRD، SEM-EDS و پروتکل ساخت از Zenodo با کنترل MD5 دریافت و در data/public_datasets/rwgs_characterization/ جانمایی شده‌اند؛ مجوز CC-BY-4.0.",
    gap: "رکوردهای بچ تولیدی دارای برچسب قبول/رد، گواهی مواد اولیه، استحکام خردایش، رطوبت و آزمون کور در سطح بچ."
  },
  {
    id: "۷", name: "احیا و جایگزینی",
    maturity: "TRL 5 تأیید نشده",
    data: "مطالعه آزمایشگاهی SCR؛ ۶ وضعیت/نمونه مرجع از کاتالیست تازه، غیرفعال و احیاشده با NOx و ترکیب اکسیدی",
    source: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7301543/",
    placement: "جدول واقعی مقاله به CSV ساختاریافته در data/public_datasets/scr_regeneration_case_study.csv تبدیل و با منشأ/محدودیت مجوز مستند شده است؛ فقط استفاده پژوهشی غیرتجاری تا روشن‌شدن حقوق.",
    gap: "سوابق واقعی احیا، هزینه، توقف، بازیابی فعالیت و عمر پس از احیا برای کاتالیست هدف."
  },
  {
    id: "۸", name: "پایش واحد مشتری",
    maturity: "TRL 5 تأیید نشده",
    data: "داده عمومی جایگزین مناسبی برای تله‌متری زنده واحد مشتری نیست.",
    source: "https://github.com/parsasohrab1/inno-sarv-oil-gas/blob/main/docs/TRL5-ROADMAP.md",
    placement: "هیچ اتصال Historian/DCS/LIMS یا داده واقعی واحد سرو در مخزن ثبت نشده است.",
    gap: "خروجی مجاز Historian و آزمایشگاه مشتری، فرهنگ تگ، زمان‌مهر و آزمون اتصال فقط‌خواندنی در محیط مرتبط."
  },
  {
    id: "۹", name: "هوشمندی فنی و اقتصادی",
    maturity: "TRL 5 تأیید نشده",
    data: "داده عمومی هزینه‌ای که با قیمت خوراک، انرژی، محصول، توقف و کاتالیست واحد سرو قابل تطبیق باشد یافت نشد.",
    source: "https://github.com/parsasohrab1/inno-sarv-oil-gas/blob/main/docs/TRL5-ROADMAP.md",
    placement: "محاسبات فعلی صرفاً شاخص شبیه‌سازی‌اند؛ داده مالی واقعی در مخزن موجود نیست.",
    gap: "هزینه‌های واقعی خرید/احیا/تعویض، نرخ تولید، انرژی، محصول، توقف و تأیید واحد مالی/فرایند."
  }
];

export default function ModuleReadiness() {
  return (
    <div className="stack">
      <div className="notice">
        وضعیت بلوغ بر اساس شواهد قابل ردیابی مخزن و منابع عمومی بررسی‌شده است. «داده واقعی پژوهشی» با «داده عملیاتی سرو» یکسان نیست. هیچ‌یک از ۹ ماژول در حال حاضر شواهد کافی برای تأیید TRL 5 ندارد؛ این صفحه شکاف‌ها را پنهان نمی‌کند.
      </div>
      <div className="grid kpis">
        <div className="card"><div className="label">کل ماژول‌ها</div><strong>۹</strong></div>
        <div className="card"><div className="label">ماژول دارای داده پژوهشی در مخزن</div><strong>۴</strong></div>
        <div className="card"><div className="label">منابع عمومی مرتبط شناسایی‌شده</div><strong>۸</strong></div>
        <div className="card"><div className="label">تأیید TRL 5</div><strong>۰</strong></div>
      </div>
      {MODULES.map((item) => (
        <article className="card stack" key={item.id}>
          <div className="compare">
            <div><div className="index">ماژول {item.id}</div><h3>{item.name}</h3></div>
            <span className="pill critical">{item.maturity}</span>
          </div>
          <p><strong>داده واقعی/منبع مرتبط:</strong> {item.data}</p>
          <p><strong>وضعیت جانمایی:</strong> {item.placement}</p>
          <p><strong>شرط تکمیل و بلوغ:</strong> {item.gap}</p>
          <p><a href={item.source} target="_blank" rel="noreferrer">مشاهده منبع داده/مستند</a></p>
        </article>
      ))}
      <div className="notice">
        مسیر پذیرش: دریافت داده خام و مجوز → ثبت چکیده‌رمز (checksum) و منشأ → پروفایل کیفیت/واحدها → جداسازی داده آموزش و آزمون → آموزش و اعتبارسنجی مستقل → آزمون یکپارچه در محیط مرتبط → گزارش شواهد و تأیید مشتری. صرف نمایش داده در داشبورد، معیار TRL 5 نیست.
      </div>
    </div>
  );
}
