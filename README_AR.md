# Scenario Lab AI – نسخة Streamlit

هذه نسخة محوّلة من الواجهة السحابية v4 إلى تطبيق Streamlit؛ لا ترفعي ملفات HTML القديمة باعتبارها تطبيق Streamlit.

## النشر على Streamlit Community Cloud
1. ارفعي الملفات `app.py` و`requirements.txt` و`README_AR.md` إلى جذر مستودع GitHub.
2. افتحي https://share.streamlit.io/ وسجلي الدخول بحساب GitHub.
3. اختاري Create app، ثم المستودع والفرع `main` والملف `app.py`.
4. في Advanced settings / Secrets أضيفي إعدادات مزود متوافق مع OpenAI Chat Completions بصيغة TOML:

```toml
AI_BASE_URL = "https://YOUR_PROVIDER/v1"
AI_MODEL = "MODEL_ID"
AI_API_KEY = "YOUR_SECRET_KEY"
```

استبدلي القيم ببيانات المزود الحقيقية. لا تضعي المفتاح في GitHub أو في كود التطبيق ولا ترسليه في المحادثة.

## حدود النسخة
- استضافة Streamlit Community Cloud لها شروط وحدود؛ المجانية لا تعني أن استدلال النموذج مجاني أو غير محدود.
- بنك الأمثلة وسياق المحادثة محفوظان مؤقتًا في جلسة التطبيق، ولا توجد قاعدة بيانات مشتركة أو حسابات مستخدمين.
- استخراج PDF/DOCX نصي؛ قد لا تُقرأ الصور الممسوحة ضوئيًا.
- تصدير Word يحفظ الاستجابة كاملة، لكن جداول Markdown قد تظهر كنص جدولي لا كجداول Word أصلية.
- لم يتم اختبار اتصال بمزود حقيقي لعدم توفر مفاتيح وبيانات المزود. استخدمي اختبار الاتصال بعد ضبط Secrets.
- يجب تحكيم المخرجات علميًا قبل اعتمادها بحثيًا أو تعليميًا.
