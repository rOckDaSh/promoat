# أدوات المونتاج المثبتة على الجهاز (`macOS x86_64`)

مرجع سريع لكل أدوات الفيديو والصوت والتفريغ ومكتبات الـ UI والـ Skills التي تم تثبيتها وتجهيزها للمونتاج على هذا الجهاز.

---

## 1. أدوات سطر الأوامر (`CLI Tools`)

| الأداة | الإصدار | المسار | الاستخدام |
|---|---|---|---|
| **HyperFrames** | `0.9.107` | `/usr/local/bin/hyperframes` | بناء ومعاينة وفحص وريندر فيديوهات HTML/GSAP (`check`, `preview`, `render`, `catalog`, `add`) |
| **Remotion CLI** | `@remotion/cli 4.0.550` | `/usr/local/bin/remotion` | بناء وريندر فيديوهات React وإضافة عناصر `remotion elements` |
| **FFmpeg** | `9.1-tessus` | `/usr/local/bin/ffmpeg` | معالجة ودمج وقص الفيديو والصوت |
| **FFprobe** | `9.1-tessus` | `/usr/local/bin/ffprobe` | فحص خصائص ومدد ومسارات ملفات الميديا |
| **yt-dlp** | `2026.12.12` | `/Library/Frameworks/Python.framework/Versions/3.13/bin/yt-dlp` | تحميل الفيديوهات والمقاطع المرجعية والصوتيات |
| **earshot** | `1.0.0` | `/Library/Frameworks/Python.framework/Versions/3.13/bin/earshot` | توليد المؤثرات الصوتية وفحص الـ onsets ومستويات الصوت |
| **shadcn** | `4.24.1` | `/usr/local/bin/shadcn` | تثبيت مكونات **Magic UI** و**Aceternity UI** و**React Bits** داخل مشاريع React / Remotion |
| **jsrepo** | `3.8.5` | `/usr/local/bin/jsrepo` | تثبيت مكونات **React Bits** عبر `jsrepo add https://reactbits.dev/r/...` |

### إعداد الشبكة في Node.js (`~/.zshrc`)
تمت إضافة السطر التالي إلى `~/.zshrc` لتجنب أخطاء `ETIMEDOUT` عند استخدام `npm` و`npx` و`hyperframes catalog` على Node 22:

```bash
export NODE_OPTIONS="--no-network-family-autoselection"
```

---

## 2. مكتبات Python (`Python 3.13.2`)

### التفريغ النصي والتوقيتات
- **`faster-whisper`** (`1.2.1`) — تفريغ الكلام وتوليد التوقيتات كلمة بكلمة للكابشن

### الصوت وتحليل الإشارة والمؤثرات
- **`earshot`** (`1.0.0` مع إضافات `measure`, `images`, `llm`)
- **`numpy`** (`2.3.5`)
- **`scipy`** (`1.18.1`)
- **`librosa`** (`1.1.0`)
- **`soundfile`** (`0.14.0`)
- **`pydub`** (`0.25.1`) + **`audioop-lts`** (`0.3.1`)
- **`soxr`** (`1.2.0`)
- **`numba`** (`0.62.1`)

### الفيديو والصورة والفحص والأتمتة
- **`opencv-python-headless`** (`5.1.0.95`) — معالجة وفحص إطارات الفيديو
- **`playwright`** (`1.66.0`) — تشغيل المتصفح (عبر `/Applications/Google Chrome.app`) لمعاينة وفحص تركيبات HTML
- **`onnxruntime`** (`1.23.2`)
- **`matplotlib`** (`3.11.2`) — رسومات وتحليلات الصوت
- **`pillow`** (`12.3.0`) — معالجة الصور والأغلفة
- **`requests`** (`2.34.2`) — طلبات الـ APIs (مثل Openverse وPromoat)
- **`yt-dlp`** (`2026.12.12`)

---

## 3. الـ Skills المثبتة (`~/.gemini/config/skills/`)

| الـ Skill | الوصف |
|---|---|
| **`hyperframes`** | دليل العمل الأساسي لبناء وتحريك وريندر فيديوهات HyperFrames |
| **`hyperframes-cli`** | مرجع أوامر HyperFrames CLI |
| **`hyperframes-registry`** | كتالوج العناصر والبلوكات الجاهزة (`~450` عنصر HTML/GSAP) |
| **`figma`** | دمج تصاميم وأصول Figma داخل فيديوهات HyperFrames |
| **`real-sfx`** | إضافة مؤثرات صوتية حقيقية وربطها بالإطارات (يضم `scripts/verify.py`, `scripts/critique.py`, `scripts/from_hyperframes.py`) |
| **`real-sound`** | بناء ومكساج وماسترينج الصوتيات للريلز والفيديوهات |
| **`earshot`** | توليد وتحليل ومقارنة المؤثرات الصوتية عبر `earshot` |

---

## 4. ملاحظات وأدوات غير مثبتة حالياً (اختيارية)

- **مكونات `Magic UI` / `Aceternity UI` / `React Bits` / `Remotion Elements`:** تُسحب مباشرة داخل كل مشروع عند إنشائه باستخدام `shadcn` أو `jsrepo` أو `remotion elements`.
- **`rembg`:** غير مثبت حالياً (يُثبّت فقط عند الحاجة لتفريغ الخلفية في سكربتات مثل `make_transparent_visuals.py`).
- **`torch` و`transformers` (`earshot[listen]`):** غير مثبتين حالياً (الوضع الحالي في `earshot` يشغّل التوليد والقياسات بدون موديلات CLAP).
- **`OBS`:** غير مثبت (بديل تسجيل اختياري).
- **أدوات الأفاتار وتحريك الشفايف المحلية واستنساخ الصوت:** مستبعدة (يتم الاعتماد على Promoat API).
