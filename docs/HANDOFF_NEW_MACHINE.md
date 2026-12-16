# دليل استكمال المشروع على جهاز جديد (`New Machine Handoff`)

هذا الدليل موجه للمستخدم ولأي AI Agent (Claude / Gemini / Antigravity) يسحب هذا المستودع على جهاز آخر ليكمل الشغل فوراً من آخر نقطة توقفنا عندها بدون إعادة استكشاف.

---

## 1. أين توقفنا الآن (الحالة الحالية)

1. **التواصل مع Promoat (`moatassem@promoat.ai`) — تم استلام الرد بتاريخ 2026-12-16:**
   - **تم استرداد `447` كريدت** وأصبح الرصيد الحالي **`454` كريدت**.
   - **الدليل التشغيلي الإنجليزي الكامل جاهز للعمل الفوري:** راجع [`DOCUMENTATION.md`](../DOCUMENTATION.md) الذي يجمع ملف الـ Skill الرسمي (`https://platform.promoat.ai/skill/SKILL.md` v1.5.0) مع كل توصيات مهندس معتصم (فيديو 45–55s في طلب واحد، أفكار ~8 ثوانٍ لتقليل الصمت، `scene_prompt` لا يعمل مع `first_frame_url`، واستخدام `fix-scene` بدون `description` بـ `~21` كريدت لإصلاح مشهد واحد مع `dry_run: true` أولاً).
   - **تنبيه تجديد الباقة:** الباقة الأسبوعية تتجدد يوم **17 ديسمبر 2026**؛ للتحويل إلى الشهرية (`$29.99/mo` لـ `2,219` كريدت ≈ 16 فيديو) ادخل `Dashboard → Change plan → Monthly` قبل يوم 17 ديسمبر (أول مرة يُدفع الفرق فقط).
   - التفاصيل الكاملة للرسالة والرد في [`docs/EMAIL_TO_MOATASSEM.md`](./EMAIL_TO_MOATASSEM.md) و[`docs/PROMOAT_ISSUES_AND_LEDGER.md`](./PROMOAT_ISSUES_AND_LEDGER.md).
2. **المسار المتبقي للصوت الماستر (`voice_fixed_yefhamak.mp3`):**
   - الملف [`voice_fixed_yefhamak.mp3`](../voice_fixed_yefhamak.mp3) (`48.43s`, `48 kHz`, `192 kbps`, محسّن عبر Adobe Podcast) هو أفضل نسخة كاملة حالياً، لكنه يحتاج تعديلاً أخيراً في مقطع **الشرط الثاني (`16.92s → 21.76s`)**:
     - `"تاني حاجة، Relevant، بيعبّر عن تخصصك عشان العميل يفهمك ويلقاك بسرعة."`
     - المشكلة 1: الجملة المدمجة صوتها أوطى بنحو `~4.5–5 dB` (`-25.6 dB RMS` مقابل `-21.0 dB RMS` لباقي الصوت).
     - المشكلة 2: كلمة `يلقاك` المطلوب أن تنطق **`ويلاقيك / ويلائييك بسرعة`** بمد واضح للياء.
   - **3 حلول جاهزة للتنفيذ عند الاستئناف:**
     - **الخيار (1) مجاني وأعلى جودة:** يسجل مصطفى جملة الشرط الثاني فقط بصوته معالجة عبر Adobe Podcast، ثم ندمجها في `voice_fixed_yefhamak.mp3` مع مطابقة مستوى الصوت (`-21.0 dB RMS`).
     - **الخيار (2) عبر Promoat `/tts` (يتطلب ≥ 10 كريدت):** توليد جملة الشرط الثاني بعد شحن الرصيد أو استرداد الكريدت من معتصم، ثم دمجها مع مطابقة الصوت.
     - **الخيار (3) محلي مجاني فوري:** رفع مستوى المقطع `16.92s–21.76s` بمقدار `+4.5 dB` فقط مع الإبقاء على النطق الحالي.
3. **مشروع المونتاج النهائي (`rockdash-live-reel/`):**
   - مجهز بهوية **RockDash** الرسمية (اللون القرمزي `#F41C27` / الخلفية الداكنة `#061125`، الفيديو الأصلي [`rockdash-live-reel/assets/presenter.mp4`](../rockdash-live-reel/assets/presenter.mp4) في مكانه بدون قص خلفية غير نظيف، عناصر الموشن في الجزء السفلي/الآمن، وكابشن Fit-Content بأسلوب RockDash).
   - بعد اعتماد الصوت النهائي: نستبدل `rockdash-live-reel/assets/vo-original.mp3`، ونحدّث توقيت الكابشن في `compositions/captions.html` و`compositions/top-motion.html` لو تغيرت المدد، ثم نعاين ونرندر الـ MP4 النهائي بدقة `1080×1920`.

---

## 2. السكربت المعتمد (النسخة الصوتية مقابل كابشن الشاشة)

### النص المنطوق بالتشكيل (للـ TTS / التسجيل)
> *ملاحظة:* كُتبت `أُوصَيَّرْ` و`بَأَرْبَعْ` صوتياً لضبط العامية المصرية، بينما في الكابشن على الشاشة تُكتب إملائياً صحيحاً (`قصير` و`بـ 4 شروط`).

```text
اسم البراند الغلط يكلفك سنين تصحيح وفلوس تسويق ع الفاضي.
5 حاجات تتأكد منها قبل ما تختار اسم مشروعك:
أول حاجة: Memorable وله قصة — اسم يعلّق من أول مرة، زي اسمنا Trickces: جمعنا Trick مع ces من آخر Success.
تاني حاجة: Relevant — يعبّر عن تخصصك عشان العميل يفهمك ويلاقيك بسرعة.
تالت حاجة: أُوصَيَّرْ وسهل النطق والكتابة — خفيف على اللسان زي Nike وUber وZain، وأي حد يكتبه صح من أول مرة.
رابع حاجة، والأهم: Protective — دوّر في مكتب العلامات التجارية في مصر أو WIPO دولياً الأول، لأن الدومين بيتعوض لكن الاسم المسجّل لأ!
خامس حاجة: الدومين والسوشيال — الأفضل تبدأ بـ dot com، أو dot ai وdot io للـ Tech والـ SaaS. تقدر تفحص الدومين في ثانية على موقعنا، وما تنساش تشيّك إن الاسم متاح على كل المنصات.
ولو عايز كتيّب مجاني فيه بَأَرْبَعْ شُروط زيادة، وإزاي تفحص الدومين والحقوق خطوة بخطوة… اكتب «براند» في الكومنتات!
```

---

## 3. خريطة الملفات والأصوات والفيديوهات

### أ) الفيديوهات الموجودة في جذر المستودع
- [`brand_video_1080p.mp4`](../brand_video_1080p.mp4) (`6.83 MB`): أول فيديو من Promoat (`partner_h3t_6fb4bc6ef02c53739033c96a2138c0cc`) — ظهر فيه لقطات تحت المكتب + لاج/إعادة صياغة نص.
- [`brand_video_v2_1080p.mp4`](../brand_video_v2_1080p.mp4) (`10.40 MB`): تاني فيديو من Promoat بالصوت v2 (`partner_h3t_d784a07bcc10e52f324b64f708b6c7ea`) — التزم بالنصف العلوي لكن به فجوة صمت `1.80s` وتكرار عند فواصل المشاهد.
- [`brand_video_final_1080p.mp4`](../brand_video_final_1080p.mp4) (`14.01 MB`): نسخة مُصلحة محلياً من `v2` بعد إزالة فجوة الصمت `1.80s` والتكرارات وتنظيف التزامن.
- [`brand_video_raw_fixed_voice.mp4`](../brand_video_raw_fixed_voice.mp4) (`14.00 MB`): الفيديو الخام بدون مونتاج مركباً عليه الصوت المحسّن (`48.4s`).
- [`brand_video_15s.mp4`](../brand_video_15s.mp4) (`4.51 MB`): مقصوص أول `15` ثانية من `brand_video_final_1080p.mp4` للاختبار السريع.
- [`brand_video_trickces_edited.mp4`](../brand_video_trickces_edited.mp4) (`29.59 MB`): ريندر مونتاج بهوية Trickces (مقسم نص ونص مع أوترو).
- [`rockdash_studio_promoat.mp4`](../rockdash_studio_promoat.mp4) (`9.10 MB`): اختبار Promoat على تصميم الاستوديو الجديد (`studio_rockdash_redesign.jpg`) — تغيّرت الخلفية من Scene 2–5 وحصلت 3 فجوات صمت.
- [`rockdash_clipB_test.mp4`](../rockdash_clipB_test.mp4) (`2.39 MB`): اختبار المقطع الثاني فقط بـ `audio_url` — أضاف مايك وهمياً ويداً متداخلة وصمتاً.
- [`rockdash_clip2_script_test.mp4`](../rockdash_clip2_script_test.mp4) (`2.06 MB`): اختبار المقطع الثاني بـ `script + voice_id` — أثبت ثبات الخلفية وعدم وجود صمت!
- [`rockdash_clip2_yela2eek.mp4`](../rockdash_clip2_yela2eek.mp4) (`2.19 MB`): تعديل مشهد المقطع الثاني (`scene_edit_video`) لاختبار نطق `يِلَائِيكْ`.

### ب) الملفات الصوتية في الجذر و`archive/user_uploads/`
- [`voice_egyptian_v1.mp3`](../voice_egyptian_v1.mp3): أول TTS بالعامية المصرية (`قصير` بالقاف، `أربعة` بدل `أربع`).
- [`voice_egyptian_v2.mp3`](../voice_egyptian_v2.mp3): تاني TTS (`أُوصَيَّرْ` و`بَأَرْبَعْ`) — ملف Whisper الخاص به في `docs/data/voice_egyptian_v2.json`.
- [`voice_15s.mp3`](../voice_15s.mp3) و[`voice_15s_sentence.mp3`](../voice_15s_sentence.mp3): نسخ مقصوصة لـ 15 ثانية من الصوت المحسّن.
- [`voice_sentence_yefhamak.mp3`](../voice_sentence_yefhamak.mp3): TTS منفصل لإصلاح كلمة `يفهمك`.
- [`voice_fixed_yefhamak.mp3`](../voice_fixed_yefhamak.mp3): **الصوت الرئيسي الحالي (48.43s)** بعد دمج `يفهمك` (يحتاج رفع مستوى المقطع `16.92s–21.76s` + تعديل `يلقاك -> يلاقيك`).
- [`rule2_clean_yela2eek.mp3`](../rule2_clean_yela2eek.mp3) و[`voice_final_yela2eek.mp3`](../voice_final_yela2eek.mp3): تجارب إصلاح `يِلَائِيكْ` (لم تعتمد بسبب قصر مد الياء).
- [`spaceship_cloned_voice.mp3`](../spaceship_cloned_voice.mp3) / [`spaceship_cloned_voice.wav`](../spaceship_cloned_voice.wav): تجارب استنساخ صوت محلية.
- مجلد [`archive/user_uploads/`](../archive/user_uploads/MANIFEST.md): يضم كل الملفات والصور والأصوات الأصلية المرفوعة أثناء العمل (بما فيها نسخ Adobe Podcast السابقة ولقطات HeyGen والهوية).

### ج) الصور والأغلفة ومعاينات الريندر
- [`studio_rockdash_redesign.jpg`](../studio_rockdash_redesign.jpg): إعادة تصميم الاستوديو بإضاءة قرمزية وشعار `RD` كـ `first_frame_url`.
- [`video_cover_1080x1920.jpg`](../video_cover_1080x1920.jpg) و[`video_cover_rockdash_1080x1920.jpg`](../video_cover_rockdash_1080x1920.jpg): أغلفة الريلز `1080×1920`.
- [`preview_sample_1.png`](../preview_sample_1.png)، [`preview_sample_2.png`](../preview_sample_2.png)، [`preview_sample_3.png`](../preview_sample_3.png): عينات تصميم الكادرات.
- [`preview_orig_red/`](../preview_orig_red/): لقطات فحص كاملة + `contact-sheet.jpg` للمشروع داخل HyperFrames (`1.5s` إلى `48.15s`).
- [`preview_clip2_script/`](../preview_clip2_script/) و[`preview_clip2_yela2eek/`](../preview_clip2_yela2eek/): إطارات فحص اختبارات المقطع الثاني.
- [`promoat_app_pricing.jpg`](../promoat_app_pricing.jpg) و[`promoat_platform_pricing.png`](../promoat_platform_pricing.png): صور مقارنة الأسعار المرفقة في الإيميل لمعتصم.

### د) مشاريع HyperFrames
1. [`rockdash-live-reel/`](../rockdash-live-reel/) *(المشروع النشط حالياً)*:
   - الفيديو الأصلي `assets/presenter.mp4` + `assets/vo-original.mp3` + المؤثرات `assets/sfx-*.wav` + `assets/bgm-trickces-bed*.wav`.
   - التراكيب: `index.html`، `cover.html`، `compositions/top-motion.html`، `compositions/captions.html`، `compositions/overlays.html`، `compositions/b13-outro.html`.
2. [`trickces-live-reel/`](../trickces-live-reel/) *(نسخة هوية Trickces المرجعية)*:
   - تحتفظ بكل الأيقونات والشعارات والـ 3D visuals في `assets/visuals/` و`assets/trickces/` و`renders/trickces_raw_render.mp4`.

---

## 4. تعليمات التشغيل السريع على الجهاز الجديد

### تشغيل معاينة وريندر HyperFrames
> ملاحظة: مجلدات `.hyperframes/` و`.transcode-cache/` و`node_modules/` مستثناة في `.gitignore`؛ سينشئها HyperFrames تلقائياً عند التشغيل.

```powershell
cd rockdash-live-reel
npx hyperframes check --json
npx hyperframes preview --background --port 3005
# عند الريندر النهائي بعد الاعتماد:
npx hyperframes render --quality looks
```

### تشغيل سكربتات Python (مراجعة الرصيد أو معالجة الصوت)
> [!CAUTION]
> جميع السكربتات داخل `scripts/` خالية من الـ API Key، وتقرأه من متغير البيئة `PROMOAT_API_KEY`.
> **لا تشغّل أي طلب مدفوع على Promoat** قبل عمل `estimate` (`0` كريدت) ومراجعة الرصيد أولاً.
> كما يُنصح بتبديل الـ API Key القديم من `https://platform.promoat.ai/partner` ← `Replace key` للأمان.

```powershell
python -m venv .voicetut-venv
.\.voicetut-venv\Scripts\Activate.ps1
$env:PROMOAT_API_KEY = "YOUR_NEW_PROMOAT_KEY"
python scripts\get_promoat_ledger.py
```
