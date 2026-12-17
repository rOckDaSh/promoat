# RockDash × Trickces × Promoat — Brand Naming Reel Workspace

المستودع الكامل لمشروع إنتاج فيديو ريلز عمودي (`1080×1920` · `9:16`) لقاعدة اختيار اسم البراند (براند **Trickces / RockDash**)، شاملاً جميع الفيديوهات، التسجيلات الصوتية، التصميمات، مشاريع **HyperFrames**، سكربتات المعالجة والـ API، وسجل المشاكل والرسالة الموجهة إلى **Promoat**.

---

## الوثائق الأساسية (ابدأ من هنا عند سحب المشروع على جهاز جديد)

| الوثيقة | المحتوى |
|---|---|
| [`DOCUMENTATION.md`](./DOCUMENTATION.md) | **الدليل الإنجليزي الشامل للعمل على Promoat Partner API** — طريقة الاستخدام المثالية (45–55s)، قواعد التسعير والباقات، أمثلة `curl` جاهزة، `fix-scene`، وتوجيهات م. معتصم المدمجة مع الـ `SKILL.md` الرسمي |
| [`PRODUCTION_LOG_POST_MOATASSEM.md`](./PRODUCTION_LOG_POST_MOATASSEM.md) | **السجل التطبيقي للمشاكل والحلول (ما بعد إيميل م. معتصم)** — كل مشاكل الـ CTA والشفايف وAdobe Podcast وحلولها الدقيقة بالـ `7` عمليات (`454 → 270` كريديت) وخريطة التجميع النهائية (`77.07s`) |
| [`VERSIONS.md`](./VERSIONS.md) | **سجل الإصدارات والفيرجنز (`v1.0.0 → v5.0.0`)** — توثيق كل نسخة وتحديثات الفيديوهات والصوتيات والمونتاج والـ UI وأدوات التشغيل |
| [`tools.md`](./tools.md) | **مرجع أدوات المونتاج المثبتة** — `HyperFrames`, `Remotion`, `FFmpeg`, `faster-whisper`, `earshot`, `shadcn`, `jsrepo` والـ Skills |
| [`docs/HANDOFF_NEW_MACHINE.md`](./docs/HANDOFF_NEW_MACHINE.md) | **دليل استكمال الشغل على أي جهاز جديد** — أين توقفنا، السكربت المعتمد بالتشكيل، شرح كل ملف صوتي وفيديو، وأوامر التشغيل |
| [`docs/PROMOAT_ISSUES_AND_LEDGER.md`](./docs/PROMOAT_ISSUES_AND_LEDGER.md) | **حصر شامل لمشاكل Promoat Partner API** + جدول الـ 14 عملية كاملة + تحديث استرداد `447` كريدت (الرصيد الحالي `454`) والتوضيحات التقنية |
| [`docs/EMAIL_TO_MOATASSEM.md`](./docs/EMAIL_TO_MOATASSEM.md) | **نص الإيميل الكامل ورد م. معتصم (`moatassem@promoat.ai`)** مع المرفقات |
| [`archive/user_uploads/MANIFEST.md`](./archive/user_uploads/MANIFEST.md) | **فهرس كل المرفقات الأصلية** المرفوعة أثناء العمل (الصور المرجعية، لقطات الأخطاء، ونسخ الصوت) |
| [`docs/data/`](./docs/data/) | ملفات **Whisper JSON** للتزامن (`voice_egyptian_v2.json` وغيرها) وحالات عمليات Promoat (`promoat_*.json`) |

---

## هيكل المستودع

```text
promoat/
├── README.md                          # هذا الملف
├── DOCUMENTATION.md                   # الدليل الإنجليزي الشامل لطريقة الاستخدام المثالية والـ API
├── .gitignore                         # استبعاد .voicetut-venv / .hyperframes / .transcode-cache / .env
├── docs/
│   ├── HANDOFF_NEW_MACHINE.md         # دليل المتابعة الشامل للأجنت والمطور
│   ├── PROMOAT_ISSUES_AND_LEDGER.md   # سجل الأعطال وكشف الرصيد (14 عملية)
│   ├── EMAIL_TO_MOATASSEM.md          # نص الإيميل والموضوع والمرفقات
│   └── data/                          # ملفات JSON للتزامن (Whisper) وحالات Promoat
├── archive/
│   └── user_uploads/                  # كل المرفقات والصور والأصوات المرفوعة خلال الجلسات
├── scripts/                           # سكربتات Python للصوت والقص والفحص وPromoat API (بدون مفاتيح سرية)
├── rockdash-live-reel/                # مشروع HyperFrames النشط (هوية RockDash + الفيديو الأصلي)
├── trickces-live-reel/                # مشروع HyperFrames المرجعي (هوية Trickces + الأصول 3D)
├── preview_orig_red/                  # لقطات فحص المونتاج + contact-sheet.jpg
├── preview_clip2_script/              # لقطات اختبار script+voice_id
├── preview_clip2_yela2eek/            # لقطات اختبار تعديل المشهد
├── brand_video_*.mp4, https_*.mp4 & rockdash_*.mp4 # كل الفيديوهات الناتجة والمعدلة والمزامنة
├── voice_*.mp3 & rule2_*.mp3          # كل النسخ الصوتية (خام / محسنة / معدلة)
├── promoat_*.jpg/.png                 # صور مقارنة الأسعار (الموبايل vs البلاتفورم)
└── studio_rockdash_redesign.jpg & video_cover_*.jpg
```

---

## تنبيه أمان سريع
- تم تنظيف جميع السكربتات والملفات للتأكد من **عدم رفع أي `API Key` (`pmat_...`)** إلى GitHub؛ كل سكربتات `scripts/` تقرأ المفتاح عبر `os.environ["PROMOAT_API_KEY"]`.
- يُنصح بتبديل مفتاح Promoat القديم من لوحة التحكم (`platform.promoat.ai/partner` ← `Replace key`) عند استئناف العمل.
