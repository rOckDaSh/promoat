# سجل الإصدارات (`VERSIONS`) — RockDash × Promoat Reel

توثيق زمني لكل إصدارات المشروع على GitHub (الكود، الفيديوهات، الصوتيات، المونتاج في HyperFrames، وأدوات البيئة).

---

## `v5.0.0` — 2026-12-18 *(الإصدار الحالي)*
**إنتاج فيديو ريلز شهادة HTTPS / Cloudflare (`53.88s`) بالصوت المستنسخ والليبسنج المزامن وماستر Adobe Podcast**

- **توليد وضبط الصوت بالعامية المصرية (`Promoat /tts`):**
  - إنتاج السكربت الكامل (`Cloudflare Free SSL / DNS / Full (strict) / Always Use HTTPS`) عبر `POST /tts` على الصوت المستنسخ (`pv_20261210T213416Z-ogljq0ru0lhknjuj`) وتنقيح النطق المصري عبر مراحل [`voice_https_cloudflare_raw.mp3`](./voice_https_cloudflare_raw.mp3) → [`v2`](./voice_https_cloudflare_v2.mp3) → [`v3`](./voice_https_cloudflare_v3.mp3) → [`v4`](./voice_https_cloudflare_v4.mp3) / [`v4_rosasi`](./voice_https_cloudflare_v4_rosasi.mp3) (`Orange / Gray` و`بلاش تختار Flexible`).
  - باتش تعديل جملة `"عشان الـ Email ما يقعش"` صوتياً في [`voice_https_cloudflare_v5.mp3`](./voice_https_cloudflare_v5.mp3) (`53.88s`) ثم تمريره على **Adobe Podcast Enhance** → [`voice_https_cloudflare_adobe.mp3`](./voice_https_cloudflare_adobe.mp3) (`48 kHz` · `mean_volume: -21.6 dB`).
- **توليد الفيديو والليبسنج والمزامنة الدقيقة (`Promoat /videos` + `FFmpeg`):**
  - توليد الفيديو الخام الأساسي [`https_video_promoat_raw.mp4`](./https_video_promoat_raw.mp4) (`partner_h3t_13f4fd300157d23e496700c491f0e524` · `720×1264` · `24 fps` · `56.25s` · `6` مشاهد · `138` كريدت) بنفس كادر الفيديو الأول وآخر CTA.
  - توليد لقطة الليبسنج البديلة لجملة `"الموقع Orange، والإيميل Gray، عشان الـ Email ما يقعش"` (`5.04s` · `18` كريدت) → [`https_email_patch_promoat_raw.mp4`](./https_email_patch_promoat_raw.mp4) (`partner_h3t_414235695fd7ecf6007f75348f7fc8b8`).
  - قص فجوات التقطيع بين المشاهد ومحاذاة `14` شريحة بالـ `10ms RMS Cross-Correlation` (أقصى انحراف لحظي `≤ 0.07s`، و`0.00s` مع صوت Adobe) لإنتاج الماستر الجاهز للمونتاج [`https_video_synced.mp4`](./https_video_synced.mp4) (`53.875s` · `720×1264` · `24 fps` · `20 MB`).
  - **الرصيد المتبقي في Promoat:** `36` كريدت.

---

## `v4.0.0` — 2026-12-17 *(Commit `5ff93ef`)*
**ترقية مشروع HyperFrames (`rockdash-live-reel/`) إلى النسخة الكاملة `77.07s` + كابشن Typing + كروت Magic UI متحركة**

- **الفيديو والصوت الكامل (`77.07s`):**
  - ربط [`rockdash-live-reel/assets/presenter_full_cta.mp4`](./rockdash-live-reel/assets/presenter_full_cta.mp4) (`77.07s`) مع ماستر Adobe Podcast [`vo-master-v2.mp3`](./rockdash-live-reel/assets/vo-master-v2.mp3) وتمديد الخلفية الموسيقية إلى [`bgm-rockdash-bed-78s.wav`](./rockdash-live-reel/assets/bgm-rockdash-bed-78s.wav) (`77.5s`).
  - تضمين [`gsap.min.js`](./rockdash-live-reel/assets/gsap.min.js) محلياً لضمان تشغيل Timeline والـ Render بدون الحاجة للإنترنت.
- **الخط والكابشن (`compositions/captions.html`):**
  - تنزيل وتوحيد خط **IBM Plex Sans Arabic** (`Regular 400`, `Medium 500`, `SemiBold 600`, `Bold 700`) في [`rockdash-live-reel/assets/fonts/`](./rockdash-live-reel/assets/fonts) وتطبيقه على كل من الكابشن والكروت.
  - بناء `40` مجموعة كابشن بتوقيت `faster-whisper` الدقيق (`173` كلمة عبر `0.00 → 77.07s`) بحركة **RTL Typing** تحافظ على اتصال الحروف العربية مع مؤشر كتابة ذهبي `|`.
  - توحيد ألوان الكابشن مع هوية RockDash السوشيال: خلفية زجاجية داكنة `#0C0D12`، نص أبيض `#FFFFFF`، تمييز ذهبي `#F5A623` وكبسولة قرمزية `#D81E2B` (بدون أي ألوان خضراء أو ظلال حمراء).
- **كروت Magic UI والفيكتورات والانتقالات (`compositions/top-motion.html` & `index.html`):**
  - إزالة الظلال الحمراء (`#red-corners`)، والأوباستي الأسود (`#scrim-bottom`)، والدومين الجانبي (`#brand-rail-left`)، والفوتر السفلي (`#rd-footer`)، واللوجو أعلى اليسار، والعنوان المكرر داخل الكروت.
  - بناء `10` مشاهد بكروت طايرة (`#0C0D12` + `#F5A623` + `#D81E2B`) وفيكتورات SVG متحركة (`Animated Flame`، `Curved AnimatedBeam + Starburst`، `Rotating Radar`، `Equalizer Voice Wave`، `OrbitingCircles + Padlock Snap`، `Bookmark Fill + Flying Plane`، `Click Ripple + Opening Book`، `Lightning Progress Ring`، و`Gift / Price Tag + BorderBeam $3`).
  - انتقالات `Slide Left` / `Slide Right` / `Slide Up` / `Slide Down` + `Camera Whip` / `Zoom-Through` / `Inverse Payoff` ومؤثرات صوتية متزامنة على `Track 5` و`Track 6`.
  - التحقق عبر `hyperframes check --json`: `OVERALL ok: True` (`0` أخطاء).

---

## `v3.1.0` — 2026-12-17 *(Commit `1592a0f`)*
**تجهيز بيئة المونتاج على macOS وإضافة [`tools.md`](./tools.md)**

- تثبيت وتوثيق: `HyperFrames 0.9.107`, `@remotion/cli 4.0.550`, `FFmpeg & FFprobe 9.1-tessus`, `faster-whisper 1.2.1`, `yt-dlp 2026.12.12`, `earshot 1.0.0`, `shadcn 4.24.1`, `jsrepo 3.8.5` وSkills (`real-sfx`, `real-sound`, `earshot`, `hyperframes*`, `figma`).

---

## `v3.0.0` — 2026-12-17 *(Commit `25a6dca`)*
**إنتاج الـ CTA الكامل + باتشات الشفايف الجراحية + ماستر Adobe v2**

- إنتاج [`brand_video_full_cta_raw.mp4`](./brand_video_full_cta_raw.mp4) (`77.07s` · `720×1264` · `24fps`) وماستر الصوت [`voice_master_adobe_clean_v2.mp3`](./voice_master_adobe_clean_v2.mp3).
- إضافة [`PRODUCTION_LOG_POST_MOATASSEM.md`](./PRODUCTION_LOG_POST_MOATASSEM.md) وسكربتات التجميع والمطابقة (`scripts/build_v3_patched.py`, `correlate_patch.py`, `correlate_p5.py`, إلخ).

---

## `v2.0.0` — 2026-12-16 *(Commit `8c1a151`)*
**التوثيق الكامل لـ Promoat API وتوثيق استرداد الكريدت**

- إضافة [`DOCUMENTATION.md`](./DOCUMENTATION.md) وتحديث سجل رد م. معتصم (`447` كريدت مستردة → `454` كريديت).

---

## `v1.0.0` — 2026-12-16 *(Commits `231e95f`, `abbcf6f`)*
**الإصدار الأساسي للريبو ومشروع الريلز (`48.40s`)**

- رفع الفيديوهات الأولية (`brand_video_1080p.mp4` إلى `brand_video_trickces_edited.mp4`) ومشاريع `rockdash-live-reel/` و`trickces-live-reel/` والوثائق التأسيسية (`README.md`, `docs/HANDOFF_NEW_MACHINE.md`, `docs/PROMOAT_ISSUES_AND_LEDGER.md`, `docs/EMAIL_TO_MOATASSEM.md`).
