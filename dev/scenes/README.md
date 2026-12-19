# المشاهد المتدرّجة (Scenes)

مصدر كتلتَي `<style id="scene-css">` و`<script id="scene-engine">` في `index.html`.

- `scene_engine.js` و`scene_css.css`: المحرّك والتنسيق.
- `scene_data_*.js`: البيانات، يولّدها `build.py` من `src/` ويتحقّق من كلّ حساب بقسمة 23.
- `test_app.py`: اختبار داخل التطبيق (الوحدة 8، `moduleId` = 7): اللغتان × 820 و390 و360 × الحركة العادية والمخفّفة.

عند أيّ تحديث: استبدل محتوى الكتلتين في `index.html` كاملاً، ثمّ ارفع `APP_VERSION` و`SW_VERSION` معاً.
التسجيل في `SCENE_DIAGRAMS` قرب `loadModuleDiagrams`؛ تُعرض المشاهد بعد المخطّطات ولا تدخل محرّر المخطّطات.
