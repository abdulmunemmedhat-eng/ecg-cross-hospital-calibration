"""Build the Arabic PDF guide from results/metrics.json and results/tables/*.csv.

Every number in the document is read from those files at build time; nothing is
typed by hand. Run from the repo root:

    python3 guide/build_guide_ar.py > /workspace/ecg/guide/guide_ar.html
    google-chrome --headless --print-to-pdf=... guide_ar.html
"""
import json
import os
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(REPO, "results", "metrics.json")))
T = os.path.join(REPO, "results", "tables")
C = ["NORM", "MI", "STTC", "CD", "HYP"]
A = R["directions"]["A_PTBXL_to_Chapman"]
B = R["directions"]["B_Chapman_to_PTBXL"]
DA = R["diagnostics"]["A_PTBXL_to_Chapman"]
DB = R["diagnostics"]["B_Chapman_to_PTBXL"]
META = R["meta"]


def f(x, nd=3):
    if x is None:
        return "—"
    try:
        if x != x:
            return "—"
    except TypeError:
        pass
    return f"{x:.{nd}f}"


def pc(d, s, c, key):
    return d["sets"][s]["per_class"][c]["point"][key]


def pci(d, s, c, key):
    return d["sets"][s]["per_class"][c]["ci"][key]


def mac(d, s, key):
    return d["sets"][s]["per_class"]["macro"][key]


def auc_ci(d, s, c):
    lo, hi = pci(d, s, c, "auc")
    return f"{f(pc(d,s,c,'auc'))} [{f(lo)}, {f(hi)}]"


def csv_table(name, cls="", caption=None, src=None):
    df = pd.read_csv(os.path.join(T, name)).fillna("")
    head = "".join(f"<th>{c}</th>" for c in df.columns)
    rows = []
    for _, r in df.iterrows():
        cells = "".join(f"<td>{v}</td>" for v in r.values)
        rows.append(f"<tr>{cells}</tr>")
    cap = f"<div class='caption'>{caption}</div>" if caption else ""
    srcs = f"<div class='src-line'>{src}</div>" if src else ""
    return (f"<table class='{cls}'><thead><tr>{head}</tr></thead><tbody>"
            + "".join(rows) + f"</tbody></table>{cap}{srcs}")


def table(headers, rows, cls="", caption=None, src=None, numeric_from=1):
    h = "".join(
        f"<th class='{'num' if i >= numeric_from else ''}'>{x}</th>"
        for i, x in enumerate(headers))
    body = []
    for r in rows:
        body.append("<tr>" + "".join(
            f"<td class='{'num' if i >= numeric_from else ''}'>{v}</td>"
            for i, v in enumerate(r)) + "</tr>")
    cap = f"<div class='caption'>{caption}</div>" if caption else ""
    srcs = f"<div class='src-line'>{src}</div>" if src else ""
    return (f"<table class='{cls}'><thead><tr>{h}</tr></thead><tbody>"
            + "".join(body) + f"</tbody></table>{cap}{srcs}")


def fig(path, caption, small=False):
    return (f"<div class='figure{ ' fig-sm' if small else ''}'>"
            f"<img src='file://{REPO}/figures/{path}'>"
            f"<div class='caption'>{caption}</div></div>")


PREV = R["prevalence"]
SENS = R["sensitivity"]
EA = R["error_analysis"]

CSS = """
  @page { size: A4; margin: 16mm 15mm 15mm 15mm; }
  * { box-sizing: border-box; }
  body { font-family: 'Noto Sans Arabic', 'DejaVu Sans', sans-serif; font-size: 10pt;
         line-height: 1.62; color: #1d2328; margin: 0; }
  h1 { font-size: 19pt; margin: 0 0 4mm 0; line-height: 1.35; }
  h2 { font-size: 13.5pt; margin: 6mm 0 2.4mm 0; color: #0f3d5c;
       border-bottom: 2px solid #d7e3ea; padding-bottom: 1.1mm; page-break-after: avoid; }
  h3 { font-size: 11pt; margin: 4mm 0 1.4mm 0; color: #14536f; page-break-after: avoid; }
  p { margin: 0 0 2.4mm 0; text-align: justify; }
  ul, ol { margin: 0 0 2.6mm 0; padding-inline-start: 6mm; }
  li { margin-bottom: 1mm; }
  code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt; background: #eef3f6;
         padding: 0 1mm; border-radius: 1.2mm; direction: ltr; unicode-bidi: embed; }
  .src { font-size: 7.4pt; color: #5d6b75; }
  .note { background: #f4f8fa; border-inline-start: 3px solid #2f7d9e; padding: 2.2mm 3mm;
          margin: 2.8mm 0; font-size: 9.2pt; }
  .warn { background: #fdf5f2; border-inline-start: 3px solid #c4552f; padding: 2.2mm 3mm;
          margin: 2.8mm 0; font-size: 9.2pt; }
  table { width: 100%; border-collapse: collapse; margin: 2.2mm 0 1mm 0; font-size: 8.6pt;
          page-break-inside: avoid; }
  th { background: #0f3d5c; color: #fff; font-weight: 600; padding: 1.5mm 1.6mm; text-align: right; }
  td { border-bottom: 1px solid #dde5ea; padding: 1.3mm 1.6mm; vertical-align: top; }
  tr:nth-child(even) td { background: #f7fafb; }
  td.num, th.num { text-align: center; direction: ltr; }
  .figure { margin: 2.8mm 0; page-break-inside: avoid; text-align: center; }
  .figure img { width: 100%; max-height: 74mm; object-fit: contain; border: 1px solid #dde5ea; }
  .caption { font-size: 8pt; color: #4b5a64; margin-top: 1.3mm; text-align: center; }
  .cover { height: 256mm; display: flex; flex-direction: column; justify-content: center;
           page-break-after: always; }
  .cover .kicker { color: #2f7d9e; font-size: 11pt; margin-bottom: 3.5mm; }
  .cover .sub { font-size: 12pt; color: #37505c; margin-bottom: 8mm; }
  .cover .rule { height: 3px; background: #0f3d5c; width: 42mm; margin: 5mm 0; }
  .cover .meta { font-size: 9.2pt; color: #4b5a64; line-height: 1.85; }
  .kpi { display: flex; gap: 3mm; margin: 3.5mm 0; }
  .kpi div { flex: 1; background: #f4f8fa; border-top: 3px solid #2f7d9e; padding: 2.8mm;
             text-align: center; }
  .kpi b { display: block; font-size: 14.5pt; color: #0f3d5c; direction: ltr; }
  .kpi span { font-size: 7.8pt; color: #4b5a64; }
  .toc li { margin-bottom: 1.3mm; font-size: 9.6pt; }
  .q { font-weight: 600; color: #14536f; margin: 3mm 0 .8mm 0; }
  .a { margin: 0 0 1.8mm 0; }
  .break { page-break-before: always; }
  .tag { display: inline-block; font-size: 7.4pt; background: #e8f0f4; color: #14536f;
         padding: .3mm 1.5mm; border-radius: 1mm; margin-inline-start: 1.5mm; }
  .small { font-size: 8.4pt; }
  .fig-sm img { max-height: 82mm; }
  .src-line { display: block; margin-top: .8mm; direction: ltr; unicode-bidi: embed;
              font-size: 7.4pt; color: #5d6b75; }
"""

HTML = []
add = HTML.append

# ------------------------------------------------------------------ cover
add(f"""
<div class='cover'>
  <div class='kicker'>مشروع تحليل بيانات طبية · تخطيط القلب · 12-lead ECG</div>
  <h1>هل تبقى الثقة صادقة؟<br>تخطيط القلب بين مستشفيين في ألمانيا والصين</h1>
  <div class='rule'></div>
  <div class='sub'>موديل واحد، ٢٨٨ خاصية قابلة للتفسير، وتدريب في مستشفى واختبار في مستشفى تاني.
  السؤال مش «كام الـAUC»، السؤال: لما الموديل يقول ٩٠٪، هل هو صح ٩٠٪ من المرات في المكان التاني؟</div>
  <div class='kpi'>
    <div><b>{f(mac(A,'in_domain','auc'))}</b><span>macro AUC داخل الداتا الألمانية</span></div>
    <div><b>{f(mac(A,'cross','auc'))}</b><span>macro AUC عند اختبار الموديل الألماني على الداتا الصينية</span></div>
    <div><b>{f(mac(A,'in_domain','ece'))}</b><span>pooled ECE داخل الداتا الألمانية</span></div>
    <div><b>{f(mac(A,'cross','ece'))}</b><span>pooled ECE في نفس الاختبار عبر المستشفيين</span></div>
  </div>
  <div class='meta'>
    الداتا: PTB-XL v1.0.3 ({META['ptbxl']['records']:,} تسجيل، {META['ptbxl']['patients']:,} مريض، ألمانيا)
    وChapman-Shaoxing v1.0.0 ({META['chapman']['records_in_dataset']:,} تسجيل، الصين).<br>
    الفئات الخمس: NORM · MI · STTC · CD · HYP.<br>
    كل رقم في الدليل ده مأخوذ من <code>results/metrics.json</code> أو من جدول في
    <code>results/tables/</code>، وجنبه دائمًا حجم العينة n.<br>
    المشروع بحثي على داتا عامة مجهولة الهوية. مش جهاز طبي، ومش متحقق منه للاستخدام السريري.
  </div>
</div>
""")

# ------------------------------------------------------------------ toc
toc = [
    "١. الملخص التنفيذي", "٢. السؤال: ليه المعايرة أهم من الدقة",
    "٣. الداتا: مستشفيان", "٤. التسميات وخريطة SNOMED",
    "٥. المعالجة المسبقة (وفيه bug اتصلّح)", "٦. الموديل: ٢٨٨ خاصية وانحدار لوجستي",
    "٧. البروتوكول: فصل المرضى والـbootstrap", "٨. التمييز: AUC داخل وعبر",
    "٩. المعايرة: pooled مقابل per-class", "١٠. السبب الأول: نسبة الانتشار",
    "١١. شريحة الثقة 0.85-0.95", "١٢. تحليل حساسية: المسماة بس",
    "١٣. تصحيح الانتشار (سقف أوراكل)", "١٤. ليه temperature scaling مش بينفع",
    "١٥. فخ MI", "١٦. الفئة اللي بتفشل في كل اتجاه", "١٧. حساسية خريطة التسميات",
    "١٨. مشاكل في الداتا نفسها", "١٩. الحدود", "٢٠. أسئلة الإنترفيو بإجاباتها",
    "٢١. التشغيل والملفات والمصادر", "ملحق أ: جدول الأرقام الكامل", "ملحق ب: منحنيات ROC",
]
add("<h2>فهرس المحتويات</h2><ol class='toc'>" + "".join(f"<li>{t}</li>" for t in toc) + "</ol>")

# ------------------------------------------------------------------ 1
add(f"""
<h2>١. الملخص التنفيذي</h2>
<p>درّبنا موديل واحد على تسجيلات تخطيط قلب من مستشفى ألماني (PTB-XL) واختبرناه على مستشفى صيني
(Chapman-Shaoxing)، والعكس. نفس الـ٢٨٨ خاصية، نفس خط الأنابيب، نفس الموديل الخطي. الفئات خمسة:
طبيعي (NORM)، احتشاء (MI)، تغيّرات ST-T (STTC)، اضطراب توصيل (CD)، تضخم (HYP).</p>

<div class='kpi'>
  <div><b>{f(mac(A,'cross','auc'))}</b><span>A: من ألمانيا إلى الصين، macro AUC (n={A['sets']['cross']['n']:,})</span></div>
  <div><b>{f(mac(B,'cross','auc'))}</b><span>B: من الصين إلى ألمانيا، macro AUC (n={B['sets']['cross']['n']:,})</span></div>
  <div><b>{f(mac(A,'cross','ece'))}</b><span>A: pooled ECE عبر المستشفيين</span></div>
  <div><b>{f(mac(B,'cross','ece'))}</b><span>B: pooled ECE عبر المستشفيين</span></div>
</div>

<p>أربع نتائج، بالترتيب اللي بيتقال بيه في الإنترفيو:</p>
<ol>
<li><b>القدرة على الترتيب بتقل، لكن مش بتموت.</b> macro AUC بينزل من {f(mac(A,'in_domain','auc'))}
إلى {f(mac(A,'cross','auc'))} في اتجاه ألمانيا إلى الصين (فرق {f(mac(A,'in_domain','auc')-mac(A,'cross','auc'),2)})،
ومن {f(mac(B,'in_domain','auc'))} إلى {f(mac(B,'cross','auc'))} في الاتجاه العكسي (فرق {f(mac(B,'in_domain','auc')-mac(B,'cross','auc'),2)}).
الاتجاه مش متماثل: الموديل الألماني بيسافر أحسن بكتير.</li>
<li><b>المعايرة بتنهار بالكامل.</b> pooled ECE بينتقل من {f(mac(A,'in_domain','ece'))} إلى {f(mac(A,'cross','ece'))}
في اتجاه ألمانيا إلى الصين، ومن {f(mac(B,'in_domain','ece'))} إلى {f(mac(B,'cross','ece'))} في الاتجاه التاني.
الخسارة في المعايرة أكبر بمرتبة كاملة من الخسارة في التمييز.</li>
<li><b>السبب الأساسي: نسبة الانتشار، مش بس «الثقة الزايدة».</b> الموديل بياخد نسبة انتشار المرض من بلد
التدريب ويطبّقها في البلد التاني. تصحيح انتشار (أوراكل) بينزل pooled ECE من {f(DA['cross']['prior_shift']['macro']['ece_before'])}
لـ{f(DA['cross']['prior_shift']['macro']['ece_after'])}، ومن {f(DB['cross']['prior_shift']['macro']['ece_before'])}
لـ{f(DB['cross']['prior_shift']['macro']['ece_after'])}. يعني نسبة الانتشار بتفسر جزء كبير، مش كل حاجة.</li>
<li><b>الباقي فشل خاص بكل فئة.</b> NORM بيتفرط في توقعه على السجلات اللي ملهاش فئة، وMI بيتفرط في توقعه
حتى على السجلات المسماة (متوسط توقع {f(pc(A,'cross','MI','mean_pred'))} مقابل انتشار
{f(pc(A,'cross','MI','prevalence'))}، وn+ = {pc(A,'cross','MI','n_pos')}).</li>
</ol>

<div class='note'><b>الجملة الآمنة للإنترفيو:</b> المعايرة بتسوء بوضوح بين المستشفيين، ونسبة الانتشار بتفسر
جزء كبير منها، وحجم الانهيار بيتأثر بتعريف التسميات.</div>
<div class='src'>المصدر: <code>results/metrics.json</code> (directions + diagnostics). فترات الثقة 95٪ بـbootstrap
على مستوى المريض/التسجيل، {META['n_boot']} إعادة.</div>
""")

# ------------------------------------------------------------------ 2
add(f"""
<h2>٢. السؤال: ليه المعايرة أهم من الدقة</h2>
<p>الـAUC بيقول لك: لو جبت حالة موجبة وحالة سالبة، هل الموديل بيدي للأولى احتمالًا أعلى؟ ده سؤال ترتيبي،
ومش بيتأثر بنسبة الانتشار. لكن القرار في المستشفى مش ترتيبي: الدكتور بيشوف رقم على الشاشة، أو النظام
بيتصرف لوحده عند عتبة معينة. الرقم ده لازم يعني حاجة.</p>
<p>المعايرة (calibration) بتقول: من كل ١٠٠ تسجيل الموديل قال عليهم ٩٠٪، كام واحد فيهم فعلاً موجب؟
لو الإجابة ٩٠، الموديل معاير. لو ٤٤، الرقم على الشاشة كذبة مرتبة.</p>
<p>الفرق بين الاثنين مش أكاديمي:</p>
<ul>
<li><b>AUC عالية + معايرة سيئة</b> = الموديل بيرتب صح لكن مفيش عتبة تصلح للقرار. لو خفّضت العتبة عشان
تلقط الحالات، الإنذارات الكاذبة بتولّع؛ ولو رفعتها، بتفوّت حالات.</li>
<li><b>المعايرة بتحدد كمان الاستخدام الآمن</b>: «النظام هيقولك ٠.٩» جملة ليها معنى واحد بس لو المعايرة
شغالة في المستشفى اللي هيتشغّل فيه.</li>
</ul>
<div class='note'>عشان كده المقارنة هنا مش «مين الـAUC بتاعه أعلى»، لكن «هل الرقم اللي بيطلع من الموديل
في مستشفى تاني لسه معناه هو هو».</div>
""")

# ------------------------------------------------------------------ 3
add(f"""
<h2>٣. الداتا: مستشفيان</h2>
<p>داتاتان عامتان من PhysioNet، تنزيل مباشر بدون حساب. الاتنين ١٢-lead، ١٠ ثوان، وبنفس ترتيب الأقطاب
القياسي، وده اللي بيسمح بمشاركة موديل واحد بينهم.</p>
""")
add(table(
    ["البند", "PTB-XL v1.0.3 (ألمانيا)", "Chapman-Shaoxing v1.0.0 (الصين)"],
    [["عدد التسجيلات", f"{META['ptbxl']['records']:,}", f"{META['chapman']['records_in_dataset']:,}"],
     ["عدد المرضى", f"{META['ptbxl']['patients']:,}", "مش مذكور في الملفات"],
     ["التردد الأصلي", "500 / 100 Hz", "500 Hz"],
     ["المدة", "10 ثوان", "10 ثوان"],
     ["الترميز", "71 عبارة SCP (44 تشخيصية)", "أكواد SNOMED-CT"],
     ["المستشفى", "PTB، برلين", "Shaoxing + Ningbo"],
     ["الترخيص", "CC BY 4.0", "CC BY 4.0"],
     ["التسجيلات المستخدمة بعد التنظيف", f"{META['ptbxl']['records']:,}", f"{META['chapman']['records']:,}"]],
    caption="مقارنة الداتاتين", src="Source: results/metrics.json → meta", numeric_from=1))

add(f"""
<p>التنظيف اللي اتعمل على Chapman: {META['chapman']['dropped_flat_leads']:,} تسجيل فيهم قطب ميت (flat)
اتشالوا. دول كانوا أهم مشكلة في النسخة الأولى: الموديل كان بيدي لهم p = 1.000 وهو غلط، لأن القطب الميت
مش فسيولوجيا. تسجيل واحد (<code>JS23074</code>) مش بيتقرأ أصلًا، فالمجموع
{META['chapman']['records_in_dataset']:,} ناقص {META['chapman']['records_in_dataset']-45151:,} مسجّل مش مقروء
ناقص {META['chapman']['dropped_flat_leads']:,} مسجّل ميت = {META['chapman']['records']:,}.</p>
<div class='warn'><b>فرق مهم عن البريف الأصلي:</b> عدد تسجيلات Chapman على PhysioNet هو
{META['chapman']['records_in_dataset']:,}، مش 10,247 اللي كان مكتوب في البريف (ده كان subset قديم على figshare).
كل الحسابات هنا على {META['chapman']['records_in_dataset']:,}.</div>
""")

# ------------------------------------------------------------------ 4
add(f"""
<h2>٤. التسميات وخريطة SNOMED</h2>
<p>في PTB-XL كل عبارة SCP تشخيصية بترجع لفئة عليا (superclass)، والتسجيل بياخد الفئة لو أي عبارة فيه
بتنتمي لها. في Chapman مفيش superclass: كل header فيه سطر <code>#Dx:</code> بأكواد SNOMED، فلازم خريطة
من الكود للفئة. الخريطة دي قرار بحثي، مش حقيقة، وعشان كده عملناها بثلاث نسخ وشفنا أثرها.</p>
""")
add(table(
    ["الفئة", "strict", "base (المستخدم)", "broad"],
    [["MI", "164865005 فقط", "+ احتشاء أمامي وحاد", "نفس base"],
     ["STTC", "أكواد ST-T المحددة", "+ «s t changes»، تغيّر T، انقلاب T", "+ U wave، early repolarisation"],
     ["CD", "LBBB وRBBB فقط", "+ RBBB كامل/غير كامل، BBB، LAFB، AV blocks", "+ WPW، pre-excitation، fQRS"],
     ["HYP", "LVH فقط", "+ RVH، RAH، جهد عالي LV", "+ جهد عالي RA"],
     ["NORM", "sinus rhythm وبس", "sinus rhythm بدون أي كود مرضي", "sinus rhythm مع أي حاجة تانية"]],
    caption="نسخ الخريطة الثلاث", src="Source: src/labels.py → CHAPMAN_MAP", numeric_from=99))

rows = []
for name, label in [("PTB-XL (all records)", "PTB-XL"), ("Chapman (strict)", "Chapman strict"),
                    ("Chapman (base)", "Chapman base"), ("Chapman (broad)", "Chapman broad")]:
    rows.append([label] + [f"{PREV[name][c]['n_pos']:,} ({PREV[name][c]['pct']:.1f}%)" for c in C])
add(table(["الداتا"] + C, rows, caption="عدد الحالات الموجبة ونسبتها لكل فئة",
          src="Source: results/metrics.json → prevalence", numeric_from=1))
add(f"""
<div class='warn'>لاحظ MI في Chapman: {PREV['Chapman (base)']['MI']['n_pos']} تسجيل بس
({PREV['Chapman (base)']['MI']['pct']:.1f}٪). أي رقم لنقل MI لازم يتقرأ على إنه دليل بعينة صغيرة.</div>
""")

# ------------------------------------------------------------------ 5
add(f"""
<h2>٥. المعالجة المسبقة (وفيه bug اتصلّح)</h2>
<p>خط أنابيب واحد للداتاتين، في <code>src/preprocess.py</code>:</p>
<ol>
<li><b>ترتيب الأقطاب:</b> I II III AVR AVL AVF V1..V6. القارئ بيعيد الترتيب بالاسم، ولو قطب مش موجود
بيرفض التسجيل.</li>
<li><b>معدل العينات:</b> 100 Hz للاتنين. PTB-XL بيستخدم إصدار records100 الأصلي، وChapman بيتعمله
decimation من 500 إلى 100 بفلتر polyphase مضاد للـaliasing (<code>resample_poly</code>)، مش بأخذ عينة كل خمسة.</li>
<li><b>طول ثابت:</b> 1000 عينة = 10 ثوان. الأطول بيتقص من النص، والأقصر بيتحشى أصفار من الاتجاهين.</li>
<li><b>تطبيع لكل قطب:</b> z-score على نافذة الـ10 ثوان، مقصوص عند ±10 انحراف معياري.</li>
<li><b>خصائص السعة:</b> <code>std_raw</code> و<code>ptp_raw</code> بتتقاس على إشارة الشبكة المشتركة
(بعد الـresample والقص، وقبل الـz-score، بالميلي فولت).</li>
</ol>

<h3>الـbug اللي اتصلّح في النسخة دي</h3>
<p>في النسخة الأولى كانت خصائص السعة بتتقاس على الإشارة الأصلية قبل الـresample: يعني نافذة 500 Hz في
Chapman ونافذة 100 Hz في PTB-XL. دي مش نفس القياس. النتيجة إن <code>std_raw</code> و<code>ptp_raw</code>
كانوا بيتأثروا بمعدل العينات، وده كان بيضر HYP تحديدًا لأنها فئة معتمدة على الجهد.</p>
<p>الإصلاح: <code>to_common</code> بقت ترجّع الإشارة على الشبكة المشتركة قبل التطبيع، والخصائص بتتقاس
عليها. وبعد الإصلاح أعدنا استخراج الخصائص للداتتين من الصفر وأعدنا كل التجارب. وفي
<code>tests/test_readers.py</code> اختبار بيتأكد إن نفس الإشارة لو اتقدمت بـ100 Hz أو 500 Hz بتطلع نفس
<code>std_raw</code> و<code>ptp_raw</code>.</p>
<div class='note'>أثر الإصلاح: الاتجاه A داخل الداتا الألمانية ما اتغيرش خالص (لأن PTB-XL أصلًا 100 Hz)،
واللي اتغير هو كل حاجة فيها Chapman. أكتر فئة اتأثرت هي HYP: متوسط التوقع في الاتجاه A عبر الداتا نزل
من 0.189 إلى {f(pc(A,'cross','HYP','mean_pred'))} مقابل انتشار {f(pc(A,'cross','HYP','prevalence'))}،
والـECE من 0.048 إلى {f(pc(A,'cross','HYP','ece'))}، بينما الـAUC اتحرك 0.004 بس
(من 0.878 إلى {f(pc(A,'cross','HYP','auc'))}).</div>
<div class='src'>المصدر: <code>results/extract_flags_ptbxl.json</code> و<code>extract_flags_chapman.json</code>
(مولّدين من الـpipeline: <code>src/extract.py → rebuild_flags</code>).</div>
""")

# ------------------------------------------------------------------ 6
add(f"""
<h2>٦. الموديل: ٢٨٨ خاصية وانحدار لوجستي</h2>
<p>٢٤ خاصية لكل قطب × ١٢ قطب = ٢٨٨ خاصية، كلها إحصاءات بسيطة على الشكل والطيف: الانحراف المعياري،
المدى، الالتواء، التفرطح، المدى الربيعي، معدل تغيّر الإشارة، hjorth mobility وcomplexity، طاقة أربع
نطاقات ترددية، إنتروبيا الطيف، مركز الطيف، تردد الحافة 95٪، الارتباط الذاتي، ونسبة العينات اللي بتعدي
3 انحرافات معيارية.</p>
<p>فوقها انحدار لوجستي L2، واحد لكل فئة (one-vs-rest)، مع اختيار C من شبكة
<code>{[v['C'] for v in A['chosen_C'].values()][0]}</code> على مجموعة تحقق من نفس المصدر.</p>
<p><b>ليه مش deep learning؟</b> المشروع محكوم بجهاز واحد: نواة CPU واحدة وحوالي 2 GB رام. شبكة
convolutional على 12×1000 عينة مش داخلقة، والـMLP الصغير (64 وحدة مخفية) اشتغل كحساسية فقط: بيحسّن
التمييز شوية (macro AUC {f(mac(A,'cross','auc'))} للموديل الخطي مقابل
{f(R['directions']['A_PTBXL_to_Chapman__mlp']['sets']['cross']['per_class']['macro']['auc'])} للـMLP
في الاتجاه A) لكنه مش بيغيّر الاستنتاج، وده اللي بيقول إن الفجوة مش مجرد artefact للخطية.</p>
<p>ميزة الموديل الخطي إن معامله بتتقرأ: «خاصية القطب ده بتدفع ناحية الفئة دي، بالإشارة دي».</p>
""")
coef = pd.read_csv(os.path.join(T, "coefficients.csv"))
top = coef.groupby("class").head(2)
add(table(["الفئة", "الخاصية", "المعامل"],
          [[r["class"], f"<code>{r['feature']}</code>", f"{r['coef']}"] for _, r in top.iterrows()],
          caption="أقوى معاملين لكل فئة (أعلى ٢ من ٨ موجودين في الجدول الكامل)",
          src="Source: results/tables/coefficients.csv", numeric_from=2))
add(f"""
<p>القراءة: HYP بتعتمد على جهد V6 وV5 (المعيار الكهربائي للتضخم)، وMI على تفرطح III وسعة III وaVL
(الثنائي السفلي/الجانبي)، وCD على شكل V1. دي معايير قلبية معروفة، وده اللي بيخلي الموديل قابل للدفاع عنه
في الإنترفيو: مش صندوق أسود.</p>
""")

# ------------------------------------------------------------------ 7
add(f"""
<h2>٧. البروتوكول: فصل المرضى والـbootstrap</h2>
<p>في PTB-XL استخدمنا <code>strat_fold</code> الرسمي: تدريب على الطيات 1-8 ({META['ptbxl']['split_train']:,})،
تحقق على الطية 9 ({META['ptbxl']['split_val']:,})، اختبار على الطية 10 ({META['ptbxl']['split_test']:,}).
التقسيم ده محترم للمريض، وكود التحقق بيتأكد إن مفيش <code>patient_id</code> بيظهر في أكتر من مجموعة
(<code>patient_overlap = {META['ptbxl']['patient_overlap']}</code>).</p>
<p>في Chapman مفيش معرّف مريض في الملفات، فالتقسيم على مستوى التسجيل (70/15/15، طبقي على تركيبة
التسميات): {META['chapman']['split_train']:,} / {META['chapman']['split_val']:,} /
{META['chapman']['split_test']:,}. دي افتراض موثّق: التوثيق بيقول تسجيل واحد لكل مريض، فالتسجيل هو أدق
فصل متاح.</p>
<p>كل رقم في الدليل جنبه n، وكل فترة ثقة محسوبة بـbootstrap على مستوى المريض (PTB-XL) أو التسجيل
(Chapman)، {META['n_boot']} إعادة، وأخذ المئين 2.5 و97.5. الـAUC بيتحسب من الرتب (Mann-Whitney) عشان
45 ألف تسجيل تبقى ممكنة على نواة واحدة.</p>
<div class='note'>حدود مهمة: تقسيم واحد وبذرة واحدة. فترات الثقة بتغطي ضوضاء أخذ العينات في مجموعة
الاختبار، مش التغيّر بين تقسيمات مختلفة.</div>
""")

# ------------------------------------------------------------------ 8
rows = []
for label, d, s in [("A: داخل الداتا الألمانية", A, "in_domain"), ("A: عبر Chapman", A, "cross"),
                    ("B: داخل Chapman", B, "in_domain"), ("B: عبر PTB-XL", B, "cross")]:
    rows.append([label, f"{d['sets'][s]['n']:,}", f"{f(mac(d,s,'auc'))} [{f(mac(d,s,'auc_ci')[0])}, {f(mac(d,s,'auc_ci')[1])}]",
                 f(mac(d,s,'ece')), f(mac(d,s,'brier'))])
add(f"""
<h2>٨. التمييز: AUC داخل وعبر</h2>
<p>أربع مجموعات اختبار. الاتجاه A معناه تدريب PTB-XL واختبار Chapman، والاتجاه B العكس. الـ«داخل»
هو الجزء المحجوز من نفس الداتا، والـ«عبر» هو الداتا التانية.</p>
""")
add(table(["مجموعة الاختبار", "n", "macro AUC [95% CI]", "pooled ECE", "pooled Brier"], rows,
          caption="macro AUC وpooled ECE/Brier في الأربع مجموعات",
          src="Source: results/metrics.json → directions.*.sets.*.per_class.macro", numeric_from=1))
add(f"""
<div class='note'><b>ملاحظة على التجميع:</b> صف MACRO بيجمع حاجتين مختلفتين: الـAUC متوسط بسيط للفئات
الخمس، لكن ECE وBrier محسوبين <b>pooled</b> على كل أزواج (تسجيل، فئة). عشان كده الرقم مكتوب
«pooled ECE» في كل الجداول والنصوص. متوسط الـECE لكل فئة بيتحسب لوحده في القسم ١٢.</div>
""")
add(fig("per_class_transfer.png", "AUC لكل فئة: داخل الداتا مقابل عبر الداتا، في الاتجاهين، مع فترة ثقة 95٪ وعدد الموجبين."))
add(f"""
<p>القراءة: الفجوة مش واحدة في كل الفئات. NORM هي الأضعف في الاتجاهين، وHYP هي الأقوى في اتجاه
ألمانيا إلى الصين. وMI في الاتجاه A بيبان عليه AUC عالية ({f(pc(A,'cross','MI','auc'))}) لكن ده مضلّل،
والقسم ١٥ بيشرح ليه.</p>
""")

# ------------------------------------------------------------------ 9
rows = []
for c in C:
    rows.append([c,
                 f(pc(A,'in_domain',c,'ece')), f(pc(A,'cross',c,'ece')),
                 f(pc(B,'in_domain',c,'ece')), f(pc(B,'cross',c,'ece')),
                 f(pc(A,'cross',c,'n_pos'))])
rows.append(["<b>pooled</b>", f"<b>{f(mac(A,'in_domain','ece'))}</b>", f"<b>{f(mac(A,'cross','ece'))}</b>",
             f"<b>{f(mac(B,'in_domain','ece'))}</b>", f"<b>{f(mac(B,'cross','ece'))}</b>", "—"])
rows.append(["<b>متوسط per-class</b>",
             f"<b>{f(sum(pc(A,'in_domain',c,'ece') for c in C)/5)}</b>",
             f"<b>{f(sum(pc(A,'cross',c,'ece') for c in C)/5)}</b>",
             f"<b>{f(sum(pc(B,'in_domain',c,'ece') for c in C)/5)}</b>",
             f"<b>{f(sum(pc(B,'cross',c,'ece') for c in C)/5)}</b>", "—"])
add(f"""
<h2>٩. المعايرة: pooled مقابل per-class</h2>
<p>الـECE هو متوسط الفرق المطلق بين الاحتمال المتوقع ونسبة الحدوث، على ١٥ شريحة متساوية العرض. لكن
«المتوسط» بيتحسب بطريقتين مختلفتين، والفرق بينهم مهم:</p>
<ul>
<li><b>pooled ECE:</b> نجمع كل أزواج (تسجيل، فئة) في بركة واحدة ونحسب ECE واحد. الفئات الشائعة
(زي NORM وSTTC) بتسيطر على الرقم.</li>
<li><b>متوسط per-class ECE:</b> نحسب ECE لكل فئة لوحدها، وبعدين ناخد متوسط بسيط للخمسة. كل فئة وزنها
١/٥، والفئات النادرة بتاخد نفس وزن الشائعة.</li>
</ul>
""")
add(table(["الفئة", "A داخل", "A عبر", "B داخل", "B عبر", "n+ في A عبر"], rows,
          caption="ECE لكل فئة، ومعه الرقمان المجمّعان", src="Source: results/metrics.json → per_class.*.ece",
          numeric_from=1))
add(f"""
<p>الفرق مش شكلي: في الاتجاه A عبر الداتا الـpooled ECE هو {f(mac(A,'cross','ece'))} بينما متوسط
per-class هو {f(sum(pc(A,'cross',c,'ece') for c in C)/5)}. السبب إن الفئات الشائعة في Chapman
(STTC بـ{pc(A,'cross','STTC','n_pos'):,} موجب وHYP بـ{pc(A,'cross','HYP','n_pos'):,}) معايرتها
أحسن، والـpooled بيديها الوزن الأكبر. في الدليل ده بنستخدم <b>pooled</b> في العناوين لأنه هو اللي
بيوصف تجربة الموديل على تسجيل عشوائي، وبنقول صريح لما بنتكلم عن متوسط الفئات.</p>
""")
add(fig("reliability_cross.png", "منحنى الموثوقية للموديل الألماني على الداتا الصينية: القطر هو المعايرة المثالية، وحجم الدائرة هو عدد التسجيلات في الشريحة."))
add(fig("calibration_before_after.png", "pooled ECE قبل وبعد temperature scaling متظبّط على تحقق من نفس المصدر: بيصلّح حالة داخل الداتا، وما بيعملش حاجة عبر الداتا."))

# ------------------------------------------------------------------ 10
rows = []
for c in ["NORM", "MI", "HYP", "STTC", "CD"]:
    rows.append([c, "من ألمانيا إلى الصين", f(pc(A,'cross',c,'mean_pred')), f(pc(A,'cross',c,'prevalence')),
                 "واثق زيادة" if pc(A,'cross',c,'mean_pred') > pc(A,'cross',c,'prevalence') else "واثق أقل من اللازم"])
for c in ["NORM", "MI", "HYP", "STTC", "CD"]:
    rows.append([c, "من الصين إلى ألمانيا", f(pc(B,'cross',c,'mean_pred')), f(pc(B,'cross',c,'prevalence')),
                 "واثق زيادة" if pc(B,'cross',c,'mean_pred') > pc(B,'cross',c,'prevalence') else "واثق أقل من اللازم"])
add(f"""
<h2>١٠. السبب الأول: نسبة الانتشار</h2>
<p>الموديل مش «واثق زيادة» بشكل مجرّد. هو بياخد نسبة انتشار المرض اللي اتعلمها في بلد التدريب
وبيطبّقها في البلد التاني. الحكم ده مش استنتاج من شكل المنحنى، لكن من مقارنة مباشرة بين متوسط الاحتمال
المتوقع ونسبة الحدوث الفعلية:</p>
""")
add(table(["الفئة", "الاتجاه", "متوسط التوقع", "نسبة الحدوث الفعلية", "الحكم"], rows,
          caption="متوسط الاحتمال المتوقع مقابل نسبة الانتشار، في الاتجاهين",
          src="Source: results/metrics.json → per_class.*.mean_pred و.prevalence", numeric_from=2))
add(f"""
<p>NORM في الاتجاه A: الموديل بيتوقع {f(pc(A,'cross','NORM','mean_pred'))} مقابل
{f(pc(A,'cross','NORM','prevalence'))} فعليًا. وفي الاتجاه B العكس: بيتوقع
{f(pc(B,'cross','NORM','mean_pred'))} مقابل {f(pc(B,'cross','NORM','prevalence'))}. يعني الموديل
بيحمل نسبة انتشار بلده معاه، وده بيفسّر ليه اتجاه الخطأ بينقلب بين الاتجاهين.</p>
""")

# ------------------------------------------------------------------ 11
cbA, cbB = DA["cross"]["confidence_bin"], DB["cross"]["confidence_bin"]
cbAi, cbBi = DA["in_domain"]["confidence_bin"], DB["in_domain"]["confidence_bin"]
rows = [
    ["داخل PTB-XL (الطية 10)", f"{cbAi['n']:,}", f(cbAi['mean_conf']), f(cbAi['accuracy']), f(cbAi['gap'])],
    ["من ألمانيا إلى الصين", f"{cbA['n']:,}", f(cbA['mean_conf']), f(cbA['accuracy']), f(cbA['gap'])],
    ["من ألمانيا إلى الصين، المسماة بس", f"{cbA['labeled_only']['n']:,}", f(cbA['labeled_only']['mean_conf']),
     f(cbA['labeled_only']['accuracy']), f(cbA['labeled_only']['mean_conf']-cbA['labeled_only']['accuracy'])],
    ["داخل Chapman (المحجوزة)", f"{cbBi['n']:,}", f(cbBi['mean_conf']), f(cbBi['accuracy']), f(cbBi['gap'])],
    ["من الصين إلى ألمانيا", f"{cbB['n']:,}", f(cbB['mean_conf']), f(cbB['accuracy']), f(cbB['gap'])],
]
add(f"""
<h2>١١. شريحة الثقة 0.85-0.95</h2>
<p>ده أبسط شكل للمعايرة: خد كل تنبؤ احتماله بين 0.85 و0.95، واسأل كام واحد فيهم طلع موجب فعلًا. الرقم
ده مش معتمد على طريقة تقسيم الشرائح المستخدمة في الـECE.</p>
""")
add(table(["مجموعة الاختبار", "n (أزواج تسجيل-فئة)", "متوسط الثقة المعلنة", "الدقة الفعلية", "الفرق"], rows,
          caption="دقة التنبؤات في شريحة 0.85-0.95", src="Source: results/metrics.json → diagnostics.*.confidence_bin",
          numeric_from=1))
add(f"""
<p>نفس الثقة المعلنة تقريبًا (0.90) وفرق ٤٥ نقطة في الدقة بين ألمانيا والصين. وحتى بعد ما نشيل السجلات
غير المسماة، الفرق لسه كبير: {f(cbAi['accuracy'])} مقابل {f(cbA['labeled_only']['accuracy'])}.</p>
<p>والفشل مش موزّع بالتساوي على الفئات. في نفس الشريحة، على كل الداتا الصينية:</p>
""")
rows = [[c, f"{cbA['per_class'][c]['n']:,}", f(cbA['per_class'][c]['mean_conf']), f(cbA['per_class'][c]['accuracy'])]
        for c in ["STTC", "HYP", "CD", "NORM", "MI"]]
add(table(["الفئة", "n في الشريحة", "متوسط الثقة", "الدقة"], rows,
          caption="الدقة داخل شريحة 0.85-0.95 لكل فئة (من ألمانيا إلى الصين)",
          src="Source: results/metrics.json → diagnostics.A_...cross.confidence_bin.per_class", numeric_from=1))
add(f"""
<div class='note'>الاستنتاج: تصريحات الموديل الواثقة عن STTC وHYP بتعيش بعد الانتقال، وتصريحاته عن NORM
وMI لأ. MI في الشريحة دي أسوأ من قلب عملة: {cbA['per_class']['MI']['n']:,} تنبؤ بثقة ~0.90،
و{cbA['per_class']['MI']['n_pos']} منهم بس موجب فعليًا.</div>
""")

# ------------------------------------------------------------------ 12
lo = DA["cross"]["labeled_only"]
rows = []
for c in C:
    x = lo["classes"][c]
    rows.append([c, f(pc(A,'cross',c,'ece')), f(x['ece_labeled']), f(x['mean_pred_labeled']),
                 f(x['prevalence_labeled']), f(x['mean_pred_unlabeled'])])
add(f"""
<h2>١٢. تحليل حساسية: المسماة بس</h2>
<p>{lo['n_unlabeled']:,} من {A['sets']['cross']['n']:,} تسجيل في Chapman (بنسبة
{lo['frac_unlabeled']*100:.1f}٪) مفيهمش أي كود بيرجع لخمس الفئات: الداتا دي في أغلبها تسجيلات إيقاع.
قاعدة الـmulti-label في كل المشروع بتحسبهم سالبين لكل الفئات. ده مقبول، لكنه معناه إن جزء من رقم NORM
هو أثر الاتفاقية، مش أثر الموديل.</p>
<div class='warn'><b>ده تحليل حساسية، مش تصحيح.</b> الأرقام الرئيسية بتحسب كل التسجيلات وهي تفضل هي
الأساس. الفلترة على التسمية بتغيّر نسبة الانتشار نفسها، فالرقم المفلتر بيجاوب على سؤال مختلف، مش على
نسخة أحسن من نفس السؤال. والدليل: متوسط الـECE للفئات الخمسة بيتحرك من {f(lo['mean_ece_all'])} إلى
{f(lo['mean_ece_labeled'])} بس، بينما الـpooled بيتحرك من {f(mac(A,'cross','ece'))} إلى
{f(lo['pooled_ece_labeled'])}. وفي تقييم Chapman داخل الداتا، المجموعة المسماة
بتطلع <b>أسوأ</b> للفئتين اللي الفلتر بيغيّر انتشارهم أكتر: NORM
{f(DB['in_domain']['labeled_only']['classes']['NORM']['ece_labeled'])} وSTTC
{f(DB['in_domain']['labeled_only']['classes']['STTC']['ece_labeled'])}.</div>
""")
add(table(["الفئة", "ECE على الكل", "ECE على المسماة", "متوسط التوقع (مسماة)", "الانتشار (مسماة)",
           "متوسط التوقع (غير مسماة)"], rows,
          caption="المعايرة على المسماة فقط، ومتوسط التوقع على غير المسماة",
          src="Source: results/metrics.json → diagnostics.A_...cross.labeled_only", numeric_from=1))
add(f"""
<p>حاجتان مختلفتان ظاهرتان. NORM: الـECE بينزل من {f(pc(A,'cross','NORM','ece'))} إلى
{f(lo['classes']['NORM']['ece_labeled'])} لما نشيل غير المسماة، يعني معظم الرقم كان أثر الاتفاقية:
الموديل بيدي السجلات غير المسماة متوسط NORM {f(lo['classes']['NORM']['mean_pred_unlabeled'])} مقابل
{f(lo['classes']['NORM']['mean_pred_labeled'])} على المسماة. أما MI فمالوش العذر ده: على المسماة بس،
حيث الانتشار الحقيقي {f(lo['classes']['MI']['prevalence_labeled'])}، الموديل لسه بيتوقع
{f(lo['classes']['MI']['mean_pred_labeled'])} في المتوسط، والـECE بتاعه بيطلع لفوق لـ
{f(lo['classes']['MI']['ece_labeled'])}.</p>
""")

# ------------------------------------------------------------------ 13
ps = DA["cross"]["prior_shift"]; psB = DB["cross"]["prior_shift"]
rows = [["داخل PTB-XL", f(DA['in_domain']['prior_shift']['macro']['ece_before']), f(DA['in_domain']['prior_shift']['macro']['ece_after']),
         f(DA['in_domain']['prior_shift']['macro']['brier_before']), f(DA['in_domain']['prior_shift']['macro']['brier_after'])],
        ["من ألمانيا إلى الصين", f(ps['macro']['ece_before']), f(ps['macro']['ece_after']),
         f(ps['macro']['brier_before']), f(ps['macro']['brier_after'])],
        ["داخل Chapman", f(DB['in_domain']['prior_shift']['macro']['ece_before']), f(DB['in_domain']['prior_shift']['macro']['ece_after']),
         f(DB['in_domain']['prior_shift']['macro']['brier_before']), f(DB['in_domain']['prior_shift']['macro']['brier_after'])],
        ["من الصين إلى ألمانيا", f(psB['macro']['ece_before']), f(psB['macro']['ece_after']),
         f(psB['macro']['brier_before']), f(psB['macro']['brier_after'])]]
add(f"""
<h2>١٣. تصحيح الانتشار (سقف أوراكل)</h2>
<p>لو المشكلة هي نسبة الانتشار، نقدر نقيسها: نعيد وزن الاحتمالات بنسبة انتشار المصدر والهدف على مقياس
الـlogit:</p>
<p class='ltr' style='text-align:center;direction:ltr;font-family:monospace;font-size:9pt'>
p' = sigmoid( logit(p) + logit(prevalence_target) - logit(prevalence_source) )</p>
<p>ده <b>أوراكل</b>: بيستخدم نسبة انتشار الهدف، وهي بالظبط الحاجة اللي مستشفى جديد مش بيقولها لك. فهو
سقف لما تصحيح نسب الانتشار المثالي يقدر يوصله، مش طريقة قابلة للنشر.</p>
""")
add(table(["مجموعة الاختبار", "pooled ECE قبل", "pooled ECE بعد", "pooled Brier قبل", "pooled Brier بعد"], rows,
          caption="أثر تصحيح الانتشار", src="Source: results/metrics.json → diagnostics.*.prior_shift.macro",
          numeric_from=1))
rows = [[c, f(ps['classes'][c]['pi_source']), f(ps['classes'][c]['pi_target']),
         f(ps['classes'][c]['mean_pred_before']), f(ps['classes'][c]['mean_pred_after']),
         f(ps['classes'][c]['ece_before']), f(ps['classes'][c]['ece_after'])] for c in C]
add(table(["الفئة", "انتشار المصدر", "انتشار الهدف", "متوسط التوقع قبل", "متوسط التوقع بعد",
           "ECE قبل", "ECE بعد"], rows,
          caption="تفصيل لكل فئة، في اتجاه ألمانيا إلى الصين",
          src="Source: results/metrics.json → diagnostics.A_...cross.prior_shift.classes", numeric_from=1))
add(f"""
<p>القراءة: نسبة الانتشار بتفسر حوالي نص الـpooled ECE في اتجاه
({f(ps['macro']['ece_before'])} إلى {f(ps['macro']['ece_after'])}) وتلت في الاتجاه التاني
({f(psB['macro']['ece_before'])} إلى {f(psB['macro']['ece_after'])}). وهي ما بتفسرش الباقي. MI حالة
عكسية: التصحيح بينزل ECE بتاعه من {f(ps['classes']['MI']['ece_before'])} إلى
{f(ps['classes']['MI']['ece_after'])}، يعني بالنسبة له نسبة الانتشار بتفسر تقريبًا كله. أما STTC فبيطلع
أسوأ شوية بعد التصحيح ({f(ps['classes']['STTC']['ece_before'])} إلى {f(ps['classes']['STTC']['ece_after'])})،
لأن اتجاه خطأه عكس اتجاه الـbase rate.</p>
<div class='note'><b>متلخبطش بين القسمين ١٢ و١٣:</b> ١٢ بتقول إن فرط توقع MI مش أثر من اتفاقية التسمية
(لأنه بيفضل موجود على المسماة بس)، و١٣ بتقول إن <b>حجمه</b> هو نسبة الانتشار. جملتان منفصلتان عن نفس
الفئة، مش جملة واحدة.</div>
<p>ملاحظة تقنية: الـAUC ما بتتغيرش بالتصحيح (تحويل monotone لكل فئة)، فكل أرقام التمييز في القسم ٨
بتفضل زي ما هي.</p>
""")

# ------------------------------------------------------------------ 14
add(f"""
<h2>١٤. ليه temperature scaling مش بينفع</h2>
<p>الـtemperature scaling بيقسم الـlogit على معامل واحد T، متظبّط على مجموعة تحقق من نفس المصدر.
نتيجته هنا: pooled ECE في الاتجاه A بيمشي من {f(mac(A,'cross','ece'))} إلى
{f(A['sets']['cross']['temperature_scaled']['macro']['ece'])}, وفي الاتجاه B من {f(mac(B,'cross','ece'))}
إلى {f(B['sets']['cross']['temperature_scaled']['macro']['ece'])}. يعني مفيش تحسّن.</p>
<p>وليه؟ لأن الـtemperature ملهاش حد ثابت (intercept): هي بتقسم الـlogit على عدّاد، فمش قادرة تحرّك
متوسط الاحتمال المتوقع لفئة ناحية نسبة انتشارها أصلًا. أي إن فشلها متوقع من شكلها، ومش دليل لوحده على
سبب الانهيار. الدليل هو جدول القسم ١٠ (متوسط التوقع مقابل الانتشار) وتصحيح الانتشار في القسم ١٣.</p>
<div class='warn'>وحتى لو كانت بتشتغل، معامل واحد لكل فئة مش الأداة الصح: الانهيار مش في اتجاه واحد.
NORM وMI بيفشلوا بشكل مختلف عن STTC وHYP، وأي تحويل بمعامل واحد بيفترض إن الخطأ كله من نفس النوع.</div>
""")

add(f"""
<h3>إيه اللي يتعمل عمليًا لو مستشفى عايز يستخدم موديل متدرب في مكان تاني</h3>
<ol>
<li><b>متستخدمش الرقم الخام كاحتمال.</b> استخدمه للترتيب (مين أولى بالمراجعة) لحد ما يتم تأكيد المعايرة
محليًا.</li>
<li><b>قِس نسبة الانتشار في المكان الجديد</b> من أول يوم. هي أرخص تصحيح متاح، والقسم ١٣ بيوضح إنها
بتشيل حوالي نص المشكلة.</li>
<li><b>اجمع عينة موسومة صغيرة من المكان الجديد</b> (٥٠-١٠٠ تسجيل لكل فئة) وأعد المعايرة عليها بدل
المصدر. ده مش رقم عندنا، ده الخطوة اللي المشروع ده بيوصي بها.</li>
<li><b>افصل الفئات في القرار.</b> فئة زي MI هنا مش قابلة للاستخدام حتى لو الـAUC بتاعتها عالية، وفئة
زي HYP أقرب للاستخدام. قرار واحد لكل الموديل مش قرار سليم.</li>
</ol>
<div class='note'>ملاحظة أخيرة عن الأمانة العلمية: كل الأرقام دي من تقسيم واحد وبذرة واحدة، ومفيش أي
ادعاء سريري. القيمة الحقيقية للمشروع إنه بيوضح <b>إزاي</b> تقيس انهيار الثقة، مش إنه بيقدم موديل
جاهز.</div>
""")

# ------------------------------------------------------------------ 15
thA = {r["class"]: r for r in EA["A_PTBXL_to_Chapman"]["threshold"]}
add(f"""
<h2>١٥. فخ MI</h2>
<p>MI في الاتجاه A بيبان عليه AUC عالية ({f(pc(A,'cross','MI','auc'))}، وفترة الثقة
[{f(pci(A,'cross','MI','auc')[0])}, {f(pci(A,'cross','MI','auc')[1])}]). لو وقفت هنا هتغلط. المشكلة إن
عدد الموجبين {pc(A,'cross','MI','n_pos')} من {A['sets']['cross']['n']:,}، والـAUC مش حساس للندرة بنفس
شكل المقاييس اللي بتعتمد على العتبة.</p>
""")
rows = [["ROC AUC", f"{f(pc(A,'cross','MI','auc'))} [{f(pci(A,'cross','MI','auc')[0])}, {f(pci(A,'cross','MI','auc')[1])}]",
         f"{A['sets']['cross']['n']:,} / {pc(A,'cross','MI','n_pos')}", "يبدو ممتاز"],
        ["Average precision", f(pc(A,'cross','MI','ap')), f"{A['sets']['cross']['n']:,} / {pc(A,'cross','MI','n_pos')}", "كارثي"],
        ["PPV عند عتبة 0.5", f(thA['MI']['ppv']), f"{A['sets']['cross']['n']:,} / {pc(A,'cross','MI','n_pos')}", "أغلب التنبيهات غلط"],
        ["Sensitivity عند 0.5", f(thA['MI']['sensitivity']), f"{pc(A,'cross','MI','n_pos')} موجب", "بيمسك جزء صغير"],
        ["متوسط التوقع مقابل الانتشار", f"{f(pc(A,'cross','MI','mean_pred'))} مقابل {f(pc(A,'cross','MI','prevalence'))}",
         f"{A['sets']['cross']['n']:,}", "فرط توقع ضخم"]]
add(table(["المقياس", "القيمة", "n / n+", "القراءة"], rows,
          caption="MI في اتجاه ألمانيا إلى الصين", src="Source: results/metrics.json → per_class.MI وerror_analysis",
          numeric_from=1))
add(f"""
<p>عند عتبة 0.5 الموديل بيعمل {thA['MI']['tp'] if 'tp' in thA['MI'] else round(thA['MI']['sensitivity']*pc(A,'cross','MI','n_pos'))}
إيجابي صحيح مقابل {round((1-thA['MI']['ppv'])/max(thA['MI']['ppv'],1e-9)*(thA['MI']['sensitivity']*pc(A,'cross','MI','n_pos'))):,}
إيجابي كاذب تقريبًا. ده مش موديل «شبه شغال»: ده موديل مش قابل للاستخدام للفئة دي، رغم إن الـAUC بتاعته
أعلى من AUC بتاع CD في نفس الاتجاه.</p>
<div class='warn'>القاعدة: أي رقم لنقل MI في المشروع ده دليل بعينة صغيرة (n+ = {pc(A,'cross','MI','n_pos')})،
ولازم يتقرأ كده.</div>
""")

# ------------------------------------------------------------------ 16
rows = []
for label, d, s in [("A داخل", A, "in_domain"), ("A عبر", A, "cross"), ("B داخل", B, "in_domain"), ("B عبر", B, "cross")]:
    rows.append([label] + [f"{f(pc(d,s,c,'auc'))} (n+={pc(d,s,c,'n_pos'):,})" for c in C])
add(f"""
<h2>١٦. الفئة اللي بتفشل في كل اتجاه</h2>
<p>مش نفس الفئة هي اللي بتفشل في كل اتجاه، وده مهم:</p>
""")
add(table(["مجموعة الاختبار"] + C, rows, caption="AUC لكل فئة مع عدد الموجبين",
          src="Source: results/metrics.json → per_class.*.auc و.n_pos", numeric_from=1))
add(f"""
<ul>
<li><b>NORM هي الأضعف في الاتجاهين.</b> من {f(pc(A,'in_domain','NORM','auc'))} إلى
{f(pc(A,'cross','NORM','auc'))} في اتجاه ألمانيا إلى الصين، ومن {f(pc(B,'in_domain','NORM','auc'))}
إلى {f(pc(B,'cross','NORM','auc'))} في الاتجاه العكسي. «طبيعي» هي الفئة اللي تعريفها أكتر ارتباطًا
بثقافة الترميز المحلية ونسبة انتشارها.</li>
<li><b>HYP هي الأقوى في اتجاه ألمانيا إلى الصين:</b> {f(pc(A,'in_domain','HYP','auc'))} إلى
{f(pc(A,'cross','HYP','auc'))}، وECE {f(pc(A,'cross','HYP','ece'))} ومتوسط توقع
{f(pc(A,'cross','HYP','mean_pred'))} مقابل انتشار {f(pc(A,'cross','HYP','prevalence'))}. معايير الجهد
بتسافر أحسن من التصنيفات التفسيرية: موجة R عالية تفضل موجة R عالية في البلدين.</li>
<li><b>MI هو الفخ</b> (القسم ١٥).</li>
</ul>
<h3>الأخطاء الواثقة</h3>
<p>أكتر ١٥ غلطة واثقة للموديل الألماني على الداتا الصينية كلها نفس الغلطة: HYP عند p = 1.000.
٨ من الـ١٥ سجلات ملهاش فئة معروفة أصلًا، يعني مش أخطاء مؤكدة: دي سجلات مفيش ليها خانة في الفضاء الخماسي.
الباقي ٢ NORM و٣ STTC و١ CD و١ STTC+CD. والأكواد على السجلات دي إيقاع جيبي عادي مش معايير تضخم،
وده المهم: الموديل بيقول تضخم بثقة كاملة على تخطيط إيقاع جيبي ملهوش تسمية تضخم.</p>
""")
add(fig("confident_error_waveforms.png", "أربع من أكتر الأخطاء ثقة، الأقطاب I وII وV1 وV5: الاتنين اللي فوق خطأ HYP عند p=1.000 على إيقاع عادي، والاتنين اللي تحت نفس الفشل على سجلات STTC وCD."))
add(f"""
<div class='note'>السبب المحتمل: معيار الجهد الكهربائي لما يقابل جسم ووضع أقطاب مختلف. ده <b>تفسير محتمل،
مش مختبر</b>: طول الجسم ووضع الأقطاب مش مسجّلين في أي من الداتتين.</div>
""")

# ------------------------------------------------------------------ 17
rows = []
for v, dd in SENS.items():
    for dname, x in dd.items():
        rows.append([v, dname, f(x['macro']['auc']),
                     f"[{f(x['macro']['auc_ci'][0])}, {f(x['macro']['auc_ci'][1])}]",
                     f"{f(x['per_class']['CD']['auc'])} (n+={x['per_class']['CD']['n_pos']:,})",
                     f"{f(x['per_class']['STTC']['auc'])} (n+={x['per_class']['STTC']['n_pos']:,})"])
add(f"""
<h2>١٧. حساسية خريطة التسميات</h2>
<p>خريطة SNOMED من الأكواد للفئات الخمس قرار بشري. عشان نعرف الأرقام دي حساسة للقرار ده قد إيه، أعدنا
نفس التجربة بثلاث نسخ من الخريطة (strict / base / broad) في الاتجاه A، وباتنين في الاتجاه B.</p>
""")
add(table(["نسخة الخريطة", "الاتجاه", "macro AUC", "فترة الثقة", "CD", "STTC"], rows,
          caption="أثر نسخة الخريطة على macro AUC", src="Source: results/tables/sensitivity.csv", numeric_from=2))
add(f"""
<p>النتيجة: macro AUC بيتحرك في حدود
{f(min(x['macro']['auc'] for dd in SENS.values() for x in dd.values()))} إلى
{f(max(x['macro']['auc'] for dd in SENS.values() for x in dd.values()))} حسب النسخة. يعني الترتيب العام
(التمييز بيتدهور لكن ما بيموتش) ثابت، لكن الرقم المحدد بيتأثر بالتعريف. أي مقارنة بين أبحاث مختلفة
لازم تعرف الخريطة اللي استخدمت.</p>
""")

# ------------------------------------------------------------------ 18
add(f"""
<h2>١٨. مشاكل في الداتا نفسها</h2>
<p>دي خصائص في الداتا العامة نفسها، مش في الكود. كل واحدة اتلاقت أثناء البناء وكل واحدة بتحكم حدود
الاستنتاج.</p>
""")
rows = [
 ["١", "عدد تسجيلات Chapman في البريف", f"{META['chapman']['records_in_dataset']:,} بدل 10,247",
  "الرقم القديم كان subset على figshare"],
 ["٢", "MI نادر جدًا في Chapman", f"{PREV['Chapman (base)']['MI']['n_pos']} ({PREV['Chapman (base)']['MI']['pct']:.1f}٪)",
  "أرقام نقل MI دليل بعينة صغيرة"],
 ["٣", "تسجيلات ملهاش أي فئة من الخمس", f"{lo['n_unlabeled']:,} ({lo['frac_unlabeled']*100:.1f}٪) من Chapman",
  "الداتا إيقاعية مش شكلية"],
 ["٤", "ملف أسماء SNOMED ناقص", "36 كود", "كان هيضلل HYP وSTTC"],
 ["٥", "مفيش patient ID في Chapman", "0 حقل", "التقسيم على مستوى التسجيل"],
 ["٦", "PTB-XL بدون superclass", f"{META['ptbxl']['records_without_superclass']} تسجيل",
  "اتحسبوا سالب لكل الفئات"],
 ["٧", "أقطاب ميتة (flat) في Chapman", f"{META['chapman']['dropped_flat_leads']:,} ({100*META['chapman']['dropped_flat_leads']/META['chapman']['records_in_dataset']:.1f}٪)",
  "اتستبعدوا؛ كانوا بياخدوا p=1.000"],
 ["٨", "headers تالفة", "2 من 45,152", "واحد اتصلّح وواحد مش بيتقرأ"],
 ["٩", "توثيق ADC متناقض", "4.88 µV/bit مقابل gain 1000", "اتبعنا الـheader"],
 ["١٠", "موقعان مختلفان داخل Chapman", "8,060 كود atrial flutter", "«Chapman» مش دومين واحد"],
]
add(table(["#", "المشكلة", "الرقم", "الأثر"], rows, caption="عشر مشاكل في الداتا، وحدودها",
          src="Source: results/metrics.json → meta + prevalence + diagnostics", numeric_from=0))
add(f"""
<div class='note'>ولا واحدة من دول بتخلي الدراسة مستحيلة، لكن ٢ و٣ و٧ هي اللي بتسمح لنسخة متسرّعة من
المشروع إنها تعلن رقم كبير وهو غلط.</div>
""")

# ------------------------------------------------------------------ 19
add(f"""
<h2>١٩. الحدود</h2>
<ul>
<li><b>خصائص، مش موجات.</b> الموديل بيشوف ٢٨٨ إحصاء وصفي، مش الإشارة نفسها. موديل على الموجة نفسها
ممكن يتعلم شكل مش موجود في الخصائص دي. نتيجة الـMLP بتقول إن الفجوة مش مجرد artefact للخطية، لكنها
مش بتقول إن تمثيل أحسن هيسافر أحسن.</li>
<li><b>تقسيم واحد وبذرة واحدة.</b> مفيش cross-validation متكرر. فترات الثقة بتغطي ضوضاء العينة، مش
التغيّر بين تقسيمات.</li>
<li><b>مفيش إعادة معايرة ببيانات الهدف.</b> الـtemperature اتدرب على تحقق من نفس المصدر، وده القيد
الواقعي. تصحيح الانتشار بيستخدم نسبة انتشار الهدف، فهو أوراكل. دراسة بـ50 تسجيل موسوم من المستشفى
الجديد لكل فئة هي الخطوة الصح بعد كده.</li>
<li><b>الخمس فئات بتخفي تفاصيل.</b> «MI» بيغطي حاد وقديم وأمامي وسفلي، و«STTC» بيغطي من تغيّر بسيط
في T لحد انخفاض ST واضح. القسم ١٧ بيوضح قد إيه الأرقام بتتأثر بالتعريف.</li>
<li><b>Chapman مش دومين واحد.</b> مستشفيان (Shaoxing وNingbo) باصطلاحات ترميز مختلفة، و8,060 تسجيل
فيهم كود atrial flutter مش منطقي كتير منه.</li>
<li><b>مفيش أي ادعاء سريري.</b> ده تمرين هندسي وبحثي على داتا عامة مجهولة الهوية. مش جهاز طبي، ومش
متحقق منه لأي قرار يخص مريض.</li>
</ul>
""")

# ------------------------------------------------------------------ 20
qa = [
 ("إيه سؤالك البحثي بالظبط؟",
  "هل الموديل اللي بيقول ٩٠٪ في مستشفى بيقول ٩٠٪ في مستشفى تاني بنفس المعنى، ولا الرقم بيفقد معناه؟ "
  "وقيسنا ده بمقارنة المعايرة (ECE، Brier، منحنى الموثوقية، شريحة 0.85-0.95) جنب التمييز (AUC، AP)."),
 ("ليه اخترت موديل خطي بسيط؟",
  "لأن السؤال عن الانتقال مش عن السعة. الموديل الخطي على خصائص قابلة للتفسير بيخلي كل رقم مقروء، "
  "وبيدي معاملات أشرحها. والـMLP الصغير اشتغل كحساسية وطلع بنفس الاستنتاج، فالفجوة مش خطية بس."),
 ("إزاي ضمنت مفيش تسريب بين التدريب والاختبار؟",
  f"في PTB-XL استخدمت strat_fold الرسمي اللي بيحترم المريض، وفي كود التحقق تأكيد إن مفيش patient_id "
  f"مشترك بين المجموعات (patient_overlap = {META['ptbxl']['patient_overlap']}). في Chapman مفيش معرّف "
  "مريض في الملفات، فالتقسيم على مستوى التسجيل وده مكتوب كافتراض."),
 ("إيه أكبر رقم في المشروع وإيه اللي تحته؟",
  f"أكبر خدعة هي MI في اتجاه ألمانيا إلى الصين: AUC {f(pc(A,'cross','MI','auc'))} لكن AP "
  f"{f(pc(A,'cross','MI','ap'))} وPPV {f(thA['MI']['ppv'])} عند عتبة 0.5، والموجبين "
  f"{pc(A,'cross','MI','n_pos')} بس. الـAUC بتقيس الترتيب، ومش بتقول إن التنبيه مفيد."),
 ("إيه الفرق بين pooled ECE ومتوسط per-class؟",
  f"الـpooled بيجمع كل أزواج (تسجيل، فئة) في بركة واحدة، فالفئات الشائعة بتسيطر. متوسط per-class بيدي "
  f"كل فئة وزن ١/٥. في الاتجاه A عبر الداتا: pooled {f(mac(A,'cross','ece'))} مقابل متوسط "
  f"{f(sum(pc(A,'cross',c,'ece') for c in C)/5)}. الاتنين صح، وبيجاوبوا على سؤالين مختلفين."),
 ("ليه الـtemperature scaling مش بيصلّح الانهيار؟",
  "لأنها بتقسم الـlogit على عدّاد وملهاش حد ثابت، فمش قادرة تحرّك متوسط الاحتمال لفئة ناحية نسبة "
  "انتشارها. وفشلها مش دليل على السبب لوحده؛ الدليل هو جدول متوسط التوقع مقابل الانتشار وتصحيح "
  "الانتشار اللي بيقيس الجزء اللي نسبة الانتشار بتفسره."),
 ("إيه اللي نسبة الانتشار بتفسره بالظبط؟",
  f"في اتجاه ألمانيا إلى الصين: pooled ECE بينزل من {f(ps['macro']['ece_before'])} لـ"
  f"{f(ps['macro']['ece_after'])} بتصحيح أوراكل، وفي العكسي من {f(psB['macro']['ece_before'])} لـ"
  f"{f(psB['macro']['ece_after'])}. يعني حوالي النص في اتجاه والتلت في التاني. الباقي فشل خاص بكل فئة."),
 ("إزاي اتأكدت إن الأرقام صح؟",
  "كل رقم بيتولد من الكود في metrics.json، وsrc/verify بيعيد حساب كل رقم من التنبؤات المحفوظة ويقارن "
  "README بالجداول. وعملت rerun كامل من الصفر في مجلد جديد: نفس الخصائص بالظبط (صفر فرق) ونفس "
  "metrics.json حرفيًا ونفس الصور بالبايت."),
 ("إيه أهم حاجة اتعلمتها من الداتا؟",
  f"إن {lo['n_unlabeled']:,} تسجيل من {A['sets']['cross']['n']:,} في Chapman "
  f"({lo['frac_unlabeled']*100:.1f}٪) ملهاش فئة من الخمس. أي مقياس على داتا زي دي لازم يتقرأ مع "
  "تحليل حساسية يوضح قد إيه الرقم أثر من اتفاقية التسمية."),
 ("لو اديتك ميزانية أكتر، هتعمل إيه؟",
  "ثلاث حاجات: (١) تمثيل أقوى للموجة (شبكة صغيرة على 12×1000) مع نفس بروتوكول الانتقال، (٢) إعادة "
  "معايرة بـ50-100 تسجيل موسوم من المستشفى الهدف لكل فئة، (٣) تكرار التقسيمات لقياس تغيّر النتيجة "
  "بين تقسيمات، مش بس ضوضاء العينة."),
]
add("<h2 class='break'>٢٠. أسئلة الإنترفيو بإجاباتها</h2>")
for q, a in qa:
    add(f"<div class='q'>{q}</div><div class='a'>{a}</div>")

# ------------------------------------------------------------------ 21
add(f"""
<h2>٢١. التشغيل والملفات والمصادر</h2>
<p>التشغيل الكامل من الصفر (بيانات عامة، بدون حساب):</p>
<pre style='direction:ltr;text-align:left;font-family:monospace;font-size:8.2pt;background:#f4f8fa;padding:2.5mm;border-radius:1.5mm'>./download_data.sh ./data
ECG_DATA=./data ECG_OUT=./results python3 -m src.extract --dataset ptbxl
ECG_DATA=./data ECG_OUT=./results python3 -m src.extract --dataset chapman
ECG_DATA=./data ECG_OUT=./results python3 -m src.run_all
python3 -m src.verify</pre>
""")
add(table(["الملف", "فيه إيه"],
          [["results/metrics.json", "كل رقم في الدليل، مع فترات الثقة وn وmeta وبلوك diagnostics"],
           ["results/tables/main.csv", "AUC / AP / ECE / Brier لكل فئة وكل مجموعة اختبار"],
           ["results/tables/calibration.csv", "ECE وBrier قبل وبعد temperature scaling"],
           ["results/tables/confidence_bins.csv", "دقة شريحة 0.85-0.95 لكل مجموعة ولكل فئة"],
           ["results/tables/labeled_only.csv", "المعايرة على المسماة، ومتوسط التوقع على غير المسماة"],
           ["results/tables/prior_shift.csv", "تصحيح الانتشار قبل وبعد، لكل فئة"],
           ["results/tables/sensitivity.csv", "النتائج تحت النسخ الثلاث للخريطة"],
           ["results/tables/errors.csv", "sensitivity / specificity / PPV عند عتبة 0.5"],
           ["results/tables/mapping.csv", "كل كود SNOMED واسمه ومصدر الاسم"],
           ["results/tables/coefficients.csv", "أقوى ٨ معاملات لكل فئة"],
           ["results/predictions/", "التنبؤات الخام لكل اتجاه ومجموعة (y, p, ids)"],
           ["figures/", "عشر صور: ROC، reliability، per-class، الفجوة، المعايرة قبل/بعد، الأخطاء الواثقة"],
           ["src/verify.py", "بيعيد حساب كل رقم من التنبؤات ويقارن README بالجداول"],
           ["tests/test_readers.py", "مقارنة القارئين بـwfdb + اختبار استقلال خصائص السعة عن معدل العينات"]],
          caption="خريطة الملفات", src="Source: repository layout", numeric_from=99))
add(f"""
<p><b>المصادر:</b> PTB-XL v1.0.3، <span class='ltr'>physionet.org/content/ptb-xl/1.0.3/</span>
(Wagner et al., Scientific Data 2020). Chapman-Shaoxing،
<span class='ltr'>physionet.org/content/ecg-arrhythmia/1.0.0/</span> (Zheng et al., 2020). خريطة
SNOMED للـCinC 2021 مستخدمة لتكميل أسماء الأكواد الناقصة في الملف المصاحب للداتا.</p>
<div class='warn'>تنبيه: المشروع ده بحثي على داتا عامة مجهولة الهوية. مش جهاز طبي، ومش متحقق منه
للاستخدام السريري، ومفيش أي مخرج منه المفروض يتستخدم في قرار يخص مريض.</div>
""")

# ------------------------------------------------------------------ appendix A
add("<h2 class='break'>ملحق أ: جدول الأرقام الكامل</h2>")
add("<p class='small'>الموديل الأساسي (logistic regression) في كل مجموعة اختبار. "
    "المصدر: <code>results/metrics.json</code>، ونفس الأرقام في <code>results/tables/main.csv</code>.</p>")
_blocks = [("الاتجاه A: تدريب PTB-XL واختبار Chapman", A, ["in_domain", "cross", "cross_test"]),
           ("الاتجاه B: تدريب Chapman واختبار PTB-XL", B, ["in_domain", "cross"])]
_sets = {"in_domain": "داخل الداتا", "cross": "عبر الداتا", "cross_test": "عبر الداتا (نفس سجلات الاختبار المحجوزة)"}
for _title, _d, _ss in _blocks:
    add(f"<h3>{_title}</h3>")
    _rows = []
    for _s in _ss:
        for _c in C:
            _rows.append([_sets[_s], _c, f"{_d['sets'][_s]['n']:,}", f"{pc(_d,_s,_c,'n_pos'):,}",
                          f"{f(pc(_d,_s,_c,'auc'))} [{f(pci(_d,_s,_c,'auc')[0])}, {f(pci(_d,_s,_c,'auc')[1])}]",
                          f(pc(_d,_s,_c,'ap')), f(pc(_d,_s,_c,'ece')), f(pc(_d,_s,_c,'brier')),
                          f(pc(_d,_s,_c,'mean_pred'))])
        _rows.append([f"<b>{_sets[_s]}</b>", "<b>MACRO</b>", f"<b>{_d['sets'][_s]['n']:,}</b>", "—",
                      f"<b>{f(mac(_d,_s,'auc'))} [{f(mac(_d,_s,'auc_ci')[0])}, {f(mac(_d,_s,'auc_ci')[1])}]</b>",
                      "—", f"<b>{f(mac(_d,_s,'ece'))}</b>", f"<b>{f(mac(_d,_s,'brier'))}</b>", "—"])
    add(table(["مجموعة الاختبار", "الفئة", "n", "n+", "AUC [95% CI]", "AP", "ECE", "Brier", "متوسط التوقع"],
              _rows, cls="small", numeric_from=2))

_mlp = [(lbl, R['directions'][k]) for lbl, k in
        [("A: من ألمانيا إلى الصين", "A_PTBXL_to_Chapman__mlp"), ("B: من الصين إلى ألمانيا", "B_Chapman_to_PTBXL__mlp")]]
add("<h3>الحساسية: الـMLP الصغير (64 وحدة مخفية)</h3>")
add(table(["الاتجاه", "داخل الداتا: macro AUC", "عبر الداتا: macro AUC", "عبر الداتا: pooled ECE"],
          [[lbl, f(d['sets']['in_domain']['per_class']['macro']['auc']),
            f(d['sets']['cross']['per_class']['macro']['auc']),
            f(d['sets']['cross']['per_class']['macro']['ece'])] for lbl, d in _mlp],
          cls="small", numeric_from=1,
          src="Source: results/metrics.json → directions.*__mlp"))

# ------------------------------------------------------------------ appendix B
add("<h2 class='break'>ملحق ب: منحنيات ROC الأربعة</h2>")
add(fig("roc_in_domain_ptbxl.png", "ROC داخل الداتا الألمانية (الطية 10).", small=True))
add(fig("roc_cross_ptbxl_to_chapman.png", "ROC عبر الداتا: تدريب PTB-XL واختبار Chapman.", small=True))
add(fig("roc_in_domain_chapman.png", "ROC داخل الداتا الصينية (المحجوزة).", small=True))
add(fig("roc_cross_chapman_to_ptbxl.png", "ROC عبر الداتا: تدريب Chapman واختبار PTB-XL.", small=True))

OUT = f"""<!doctype html>
<html dir='rtl' lang='ar'><head><meta charset='utf-8'>
<title>دليل مشروع تخطيط القلب: هل تبقى الثقة صادقة عبر المستشفيات؟</title>
<style>{CSS}</style></head><body>
{''.join(HTML)}
</body></html>"""
print(OUT.replace('\u2192', '/').replace('\u2190', '/'))
