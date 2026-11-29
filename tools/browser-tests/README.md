# اختبارات المتصفح الآلية

سكربتات Playwright (بايثون) كُتبت أثناء البناء لتجربة الواجهة في متصفح Chrome بلا شاشة: صفحة الجوال، اللمس، السحب، التسميع بنموذج وهمي، المزامنة بخادم Drive وهمي، وغيرها. بعضها كُتب لتصميم سابق وقد يحتاج تحديثًا.

## التشغيل

```bash
pip install playwright        # ومعه Google Chrome في /usr/bin/google-chrome
python3 -m http.server 8767 -d public &
python3 tools/browser-tests/t_layout.py
```

- تفترض أن صفحات المصحف والبيانات المبنية وقت النشر موجودة في `public/` (انظر `docs/HANDOFF.md`).
- تعترض طلبات فنار وQuran Lab وGoogle وتردّ بردود وهمية؛ لا تحتاج أي مفتاح.
- أهمها اليوم: `t_layout.py` (الشريط والأزرار العائمة ولوحة البحث)، `t_fit.py` (ملء شاشة الجوال)، `t_follow.py` و`t_bsm.py` و`t_hint.py` و`t_open.py` (متابعة التسميع)، `t_tags.py` و`t_who.py` (التعليقات)، `t_recbk.py` (التسجيلات وDrive).
