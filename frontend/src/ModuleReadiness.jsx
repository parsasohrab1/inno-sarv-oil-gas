const MODULES = [
  {
    id: "۱", name: "دوقلوی دیجیتال کاتالیست",
    maturity: "TRL 5 تأیید نشده",
    data: "TheMeCat (۷۷۹ ردیف)، DME-Berty-type (۲۳۱ ردیف)، MSR-CSM (۴۴۰ نقطه قابل استفاده) و CatTestHub (بیش از ۲۵۰ رکورد شناسایی‌شده)",
    source: "https://www.sciencedirect.com/science/article/pii/S0021951724006158",
    placement: "TheMeCat، DME-Berty-type و MSR-CSM در مخزن محلی ثبت و به دوقلو/عملکرد/بهینه‌سازی متصل شده‌اند؛ داده Berty-type جایگزین فایل خام Berty-CZA Edmond نیست.",
    gap: "داده هم‌زمان فرمولاسیون، مشخصات خوراک، شرایط راکتور و خروجی واقعی همان کاتالیست؛ آزمون کور در محیط مرتبط."
  },
  {
    id: "۲", name: "پیش‌بینی عملکرد",
    maturity: "TRL 5 تأیید نشده",
    data: "TheMeCat (۷۷۹)، Methanol-ML (۱٬۲۳۴)، Ni-methanation (۵٬۰۲۸)، به‌علاوه ۱۷۸ رکورد بنزن→سیکلوهگزن و ۱۳۵ رکورد ETH",
    source: "https://github.com/parsasohrab1/inno-sarv-oil-gas/tree/main/data/public_datasets",
    placement: "مجموعه‌های پژوهشی در مخزن و تب داده‌های مرجع ثبت شده‌اند؛ هر مدل در دامنه واکنش و منبع خودش محدود است.",
    gap: "داده آزمایشگاهی/عملیاتی کاتالیست‌های مورد استفاده سرو و اعتبارسنجی مستقل در دامنه هدف."
  },
  {
    id: "۳", name: "غیرفعال‌شدن و عمر باقی‌مانده",
    maturity: "TRL 5 تأیید نشده",
    data: "داده زمان‌روی‌جریان MSR-CSM (۴۴۰ نقطه قابل استفاده)، Ni-methanation (۵٬۰۲۸) و Pd-CeO2-TOS (۳٬۶۷۷)؛ فایل خام Berty-CZA هنوز مسدود است.",
    source: "https://b2find.eudat.eu/dataset/3bf1f6b9-856f-54b0-b7ec-627a04fde32e",
    placement: "سری‌های زمانی MSR/Ni/Pd به ماژول غیرفعال‌سازی متصل شده‌اند؛ Edmond فقط فراداده دارد و هیچ داده خام Berty-CZA دریافت نشده.",
    gap: "سری زمانی طولانی و چندچرخه‌ای از خانواده کاتالیست هدف؛ تاریخچه احیا/تعویض و آزمون پیش‌بینی آینده‌نگر RUL."
  },
  {
    id: "۴", name: "بهینه‌سازی شرایط عملیاتی",
    maturity: "TRL 5 تأیید نشده",
    data: "WGS-Chattoraj-2023: ۸٬۹۰۸ ردیف خام، ۸٬۳۹۷ پس از فیلتر و ۸۲ گروه مطالعه؛ دیتاست ۸٬۷۱۵ رکوردی مقاله ۲۰۲۶ هنوز فایل خام ندارد.",
    source: "https://www.sciencedirect.com/science/article/pii/S1226086X2600345X",
    placement: "نسخه محلی WGS 2023 در بهینه‌سازی جانمایی شده و از مجموعه ۲۰۲۶ جدا نگه داشته شده است؛ مجوز بازتوزیع نسخه محلی تأیید نشده.",
    gap: "قیود مصوب فرایندی، داده خوراک/محصول/انرژی و replay یا shadow test روی داده واحد هدف؛ بدون فرمان کنترلی."
  },
  {
    id: "۵", name: "اولویت‌بندی تحقیق و توسعه",
    maturity: "TRL 5 تأیید نشده",
    data: "ETH Zurich: ۱۳۵ ردیف؛ TheMeCat: ۷۷۹؛ Methanol-ML: ۱٬۲۳۴؛ داده‌های پژوهشی برای غربالگری و رتبه‌بندی.",
    source: "https://zenodo.org/records/11639494",
    placement: "ETH و مجموعه‌های متانول در مخزن داده‌های پژوهشی موجودند؛ هیچ‌کدام به‌تنهایی فرمولاسیون/نتایج اختصاصی سرو نیستند.",
    gap: "داده طراحی آزمایش، فرمولاسیون، شرایط ساخت و نتایج آزمون واقعی سرو؛ آزمون آینده‌نگر برای رتبه‌بندی."
  },
  {
    id: "۶", name: "کنترل کیفیت ساخت",
    maturity: "TRL 5 تأیید نشده",
    data: "XRD و SEM-EDS مجموعه RWGS، داده Pd-CeO2-TOS، TheMeCat و Methanol-ML با BET/STY؛ داده‌های آزمایشگاهی مرجع.",
    source: "https://zenodo.org/records/13474908",
    placement: "فایل‌های RWGS با MD5 ثبت شده‌اند؛ ویژگی‌های BET/STY به تب کیفیت متصل‌اند، اما برای QC صنعتی برچسب بچ و آزمون‌های مکانیکی لازم است.",
    gap: "رکوردهای بچ تولیدی دارای برچسب قبول/رد، گواهی مواد اولیه، استحکام خردایش، رطوبت و آزمون کور در سطح بچ."
  },
  {
    id: "۷", name: "احیا و جایگزینی",
    maturity: "TRL 5 تأیید نشده",
    data: "مطالعه SCR با ۶ وضعیت/نمونه مرجع + ۶ ردیف شواهد ادبیات احیا و بازیابی فعالیت.",
    source: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7301543/",
    placement: "CSV موردی SCR با محدودیت غیرتجاری و شواهد ادبیات در مخزن ثبت شده؛ مدل عمومی احیا یا داده عملیاتی سرو نیست.",
    gap: "سوابق واقعی احیا، هزینه، توقف، بازیابی فعالیت و عمر پس از احیا برای کاتالیست هدف."
  },
  {
    id: "۸", name: "پایش واحد مشتری",
    maturity: "TRL 5 تأیید نشده",
    data: "زیرمجموعه Tennessee-Eastman با ۲۷٬۱۰۳ ردیف قابل استفاده، به‌علاوه داده‌های Ni/Pd؛ هیچ داده Historian سرو.",
    source: "https://github.com/parsasohrab1/inno-sarv-oil-gas/blob/main/docs/TRL5-ROADMAP.md",
    placement: "TEP به پایش فرایند متصل شده اما شبیه‌سازی و زیرمجموعه است؛ نسخه محلی TEP مجوز بازتوزیع تأییدشده ندارد و اتصال Historian سرو وجود ندارد.",
    gap: "خروجی مجاز Historian و آزمایشگاه مشتری، فرهنگ تگ، زمان‌مهر و آزمون اتصال فقط‌خواندنی در محیط مرتبط."
  },
  {
    id: "۹", name: "هوشمندی فنی و اقتصادی",
    maturity: "TRL 5 تأیید نشده",
    data: "CatCost 1.1.1: ۱۸ شیت، ۷۱٬۵۱۵ سلول پُرشده و ۱۵٬۹۴۱ فرمول؛ مرجع محاسبات CapEx/OpEx کاتالیست.",
    source: "https://catcost.chemcatbio.org/disclaimer",
    placement: "CatCost فقط در نسخه محلی و برای استفاده داخلی غیرتجاری موجود است؛ بازتوزیع/کاربرد تجاری بدون مجوز جداگانه مجاز نیست. هزینه واقعی سرو، قیمت‌های جاری، انرژی و downtime وارد نشده‌اند.",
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
        <div className="card"><div className="label">ماژول دارای داده پژوهشی/مرجع در مخزن</div><strong>۹</strong></div>
        <div className="card"><div className="label">منابع و رکوردهای ردیابی‌شده</div><strong>۱۶</strong></div>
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
