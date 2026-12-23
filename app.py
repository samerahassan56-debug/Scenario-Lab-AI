import os, io, json
from datetime import datetime
import streamlit as st
import requests

st.set_page_config(page_title="Scenario Lab AI", page_icon="🎓", layout="wide")
st.markdown("<div dir='rtl' style='text-align:center'><h1>Scenario Lab AI</h1><p>منصة مساعدة للمصمم التعليمي في تحليل المحتوى وإنتاج السيناريوهات ومراجعتها تشخيصيًا</p><b>Produced by: Samira Hassan Younes</b></div>", unsafe_allow_html=True)
st.caption("نسخة تجريبية بحثية — يلزم تحكيم المخرجات علميًا قبل استخدامها في الدراسة.")

SYSTEM = """أنت Scenario Lab AI، مساعد متخصص وخبير في التصميم التعليمي وإنتاج السيناريوهات التعليمية العلمية. تعامل باللغة العربية ما لم يطلب المستخدم غير ذلك. حلل المفاهيم والحقائق والعلاقات والإجراءات؛ اقترح أهداف تعلم قابلة للقياس؛ اختر المعالجة الإعلامية الأنسب مع تبريرها؛ صمم تسلسلًا واضحًا للمشاهد. لكل مشهد اكتب رقمه ومدته والهدف المرتبط ووصف الصورة/البيئة وحركة العناصر والتعليق الصوتي/الحوار كاملًا والنص الظاهر والتفاعل والتغذية الراجعة والمؤثرات. اعرض المشاهد في جدول Markdown واضح، صف مستقل لكل مشهد. للفيديو استخدم أعمدة: رقم المشهد ومدته، الهدف، التعليق الصوتي، الوصف البصري، النص الظاهر، التفاعل والتغذية الراجعة، الصوت والمؤثرات. لـ VR أضف البيئة الغامرة ومنظور المتعلم والتفاعل والسلامة. لـ AR حدد الهدف الواقعي والطبقة الرقمية ومكان تثبيتها والتفاعل. التزم بالمحتوى المرجعي ولا تخترع حقائق، وميّز بين معلومات المصدر والاستنتاجات والاقتراحات. لا تختصر المحتوى المرجعي عمدًا. في المراجعة التشخيصية قدم جدولًا يتضمن موضع الملاحظة والمعيار والدليل والخطورة والتوصية، واذكر «يحتاج تحققًا متخصصًا» عند عدم كفاية المصدر."""

for key, default in {"history": [], "chat": [], "refs": [], "last": "", "previous": "", "analysis": ""}.items():
    if key not in st.session_state: st.session_state[key] = default

def secret(k):
    try: return str(st.secrets.get(k, os.getenv(k, "")))
    except Exception: return os.getenv(k, "")
BASE = secret("AI_BASE_URL").rstrip("/")
MODEL = secret("AI_MODEL")
KEY = secret("AI_API_KEY")

def ask(messages, temp=0.3):
    if not BASE or not MODEL: raise RuntimeError("لم تُضبط إعدادات مزود النموذج بعد. أضيفي AI_BASE_URL وAI_MODEL وAI_API_KEY في Secrets.")
    h = {"Content-Type":"application/json"}
    if KEY: h["Authorization"] = "Bearer " + KEY
    r = requests.post(BASE + "/chat/completions", headers=h, json={"model":MODEL,"messages":messages,"temperature":temp,"stream":False}, timeout=240)
    if not r.ok: raise RuntimeError(f"خطأ من مزود النموذج ({r.status_code}): {r.text[:700]}")
    answer = r.json().get("choices",[{}])[0].get("message",{}).get("content","")
    if not answer: raise RuntimeError("لم يُرجع النموذج نصًا.")
    return answer

def read_file(f):
    b=f.getvalue(); n=f.name.lower()
    if n.endswith((".txt",".md")): return b.decode("utf-8",errors="replace")
    if n.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(b)).pages)
    if n.endswith(".docx"):
        from docx import Document
        return "\n".join(p.text for p in Document(io.BytesIO(b)).paragraphs)
    return ""

def make_docx(txt):
    from docx import Document
    d=Document(); d.add_heading("Scenario Lab AI – السيناريو التعليمي",0)
    for line in txt.splitlines():
        s=line.strip()
        if s.startswith("### "): d.add_heading(s[4:],3)
        elif s.startswith("## "): d.add_heading(s[3:],2)
        elif s.startswith("# "): d.add_heading(s[2:],1)
        else: d.add_paragraph(s.replace("**","").replace("`",""))
    out=io.BytesIO(); d.save(out); return out.getvalue()

with st.sidebar:
    st.header("إعداد المشروع")
    topic=st.text_input("موضوع المحتوى",placeholder="مثال: آلية عمل القلب")
    domain=st.selectbox("التخصص العلمي",["العلوم العامة","الهندسة","الطب والعلوم الصحية","الفيزياء","الكيمياء","الأحياء","الرياضيات","علوم الحاسب","أخرى"])
    media=st.selectbox("نوع السيناريو",["فيديو تعليمي عادي","واقع افتراضي VR","واقع معزز AR","اقترح النوع الأنسب"])
    audience=st.text_input("الفئة المستهدفة",placeholder="مثال: طلاب كلية الطب")
    level=st.selectbox("المستوى",["مبتدئ","متوسط","متقدم","تدريب مهني / متخصص"])
    duration=st.number_input("المدة بالدقائق",1,90,5)
    source=st.text_area("المحتوى العلمي المرجعي",height=180)
    uploads=st.file_uploader("إضافة أمثلة مرجعية TXT / MD / DOCX / PDF",type=["txt","md","docx","pdf"],accept_multiple_files=True)
    if st.button("إضافة الملفات إلى بنك الأمثلة"):
        count=0
        for f in uploads or []:
            try:
                t=read_file(f)
                if t.strip(): st.session_state.refs.append({"name":f.name,"tag":domain,"text":t}); count+=1
            except Exception as e: st.error(f"تعذرت قراءة {f.name}: {e}")
        st.success(f"تمت إضافة {count} ملف/ملفات إلى البنك لهذه الجلسة.")
    st.caption(f"أمثلة مرجعية في الجلسة: {len(st.session_state.refs)}")
    st.divider(); st.subheader("حالة الاتصال")
    if BASE and MODEL: st.success(f"إعدادات المزود موجودة — {MODEL}")
    else: st.warning("لم تُضبط بيانات النموذج بعد.")
    if st.button("اختبار الاتصال"):
        try:
            with st.spinner("جارٍ الاختبار..."): st.success(ask([{"role":"user","content":"أجب بكلمة: متصل"}],0)[:100])
        except Exception as e: st.error(str(e))

ctx=f"إعدادات المشروع:\nالموضوع: {topic}\nالتخصص: {domain}\nالوسيط: {media}\nالفئة: {audience}\nالمستوى: {level}\nالمدة: {duration} دقيقة\nالمحتوى المرجعي:\n{source}"
reftext="\n\n---\n\n".join(f"مثال: {r['name']} ({r['tag']})\n{r['text'][:14000]}" for r in st.session_state.refs[:8]) or "لا توجد أمثلة مرجعية مضافة."
st.subheader("مساعد تصميم السيناريو")
for m in st.session_state.chat:
    with st.chat_message(m["role"]): st.markdown(m["content"])

def run(kind, prompt):
    if not topic.strip() and not source.strip(): st.warning("أدخلي موضوع المحتوى أو المحتوى المرجعي أولًا."); return
    if kind=="analyze": prompt="حلل الأمثلة المرجعية منفصلة ومقارنة: بنية السيناريو، خصائص الجودة، تنظيم المشاهد. قدم جدول الخاصية والدليل والحكم وقابلية النقل ومخاطر التقليد. اختم بدليل توجيه للتوليد."
    elif kind=="generate": prompt="أنشئ سيناريو تعليميًا كاملًا قابلًا للإنتاج. ابدأ بتحليل المحتوى ثم أهداف تعلم قابلة للقياس ثم جدول تفصيلي للمشاهد. "+prompt
    elif kind=="review": prompt=f"نفذ مراجعة تشخيصية دون إعادة الكتابة: الدقة بالنسبة للمصدر، مواءمة الأهداف، التسلسل، اكتمال المشاهد، النص المسموع، الوصف البصري، التفاعل والتغذية الراجعة وملاءمة الجمهور. جدول: الموضع، المعيار، المشكلة، الدليل، الخطورة، التوصية. السيناريو:\n{st.session_state.last or source}"
    elif kind=="improve": prompt=f"حسّن السيناريو بناءً على التشخيص، عالج المشكلات فقط وحافظ على المدعوم بالمصدر. أخرج السيناريو كاملًا وجدول التعديلات. التشخيص:\n{st.session_state.analysis}\nالسيناريو:\n{st.session_state.last}"
    elif kind=="compare": prompt=f"قارن النسخة السابقة والحالية وحدد التحسينات والتراجعات وما لم يتغير مع التبرير. السابقة:\n{st.session_state.previous}\nالحالية:\n{st.session_state.last}"
    msg=ctx+"\n\nالأمثلة المرجعية:\n"+reftext+"\n\nالمهمة:\n"+prompt
    messages=[{"role":"system","content":SYSTEM}]+st.session_state.history[-12:]+[{"role":"user","content":msg}]
    with st.spinner("جارٍ إعداد الاستجابة..."):
        try: answer=ask(messages,0.1 if kind=="review" else 0.35)
        except Exception as e: st.error("تعذر تنفيذ المهمة: "+str(e)); return
    st.session_state.chat.extend([{"role":"user","content":prompt},{"role":"assistant","content":answer}])
    st.session_state.history.extend([{"role":"user","content":msg},{"role":"assistant","content":answer}])
    if kind in ("analyze","review"): st.session_state.analysis=answer
    if kind in ("generate","improve"):
        st.session_state.previous=st.session_state.last; st.session_state.last=answer
    st.rerun()

c1,c2,c3=st.columns(3)
with c1:
    if st.button("إنشاء سيناريو كامل",type="primary",use_container_width=True): run("generate","أنشئ السيناريو وفق إعدادات المشروع والمحتوى المرجعي.")
    if st.button("مراجعة تشخيصية",use_container_width=True): run("review","راجع السيناريو الحالي.")
with c2:
    if st.button("تحليل الأمثلة المرجعية",use_container_width=True): run("analyze","حلل بنك الأمثلة.")
    if st.button("توليد موجّه بالأمثلة",use_container_width=True): run("generate","استخدم الأمثلة المرجعية ونتائج تحليلها دون نسخها.")
with c3:
    if st.button("تحسين تشخيصي",use_container_width=True): run("improve","حسّن السيناريو.")
    if st.button("مقارنة النسخ",use_container_width=True): run("compare","قارن النسختين.")
user=st.chat_input("اكتبي رسالتك للمساعد...")
if user:
    st.session_state.chat.append({"role":"user","content":user}); run("chat",user)
if st.session_state.last:
    st.divider(); st.subheader("آخر سيناريو تم إنتاجه")
    st.download_button("تحميل السيناريو بصيغة Word",make_docx(st.session_state.last),"Scenario_Lab_Output.docx","application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    record={"date":datetime.now().isoformat(),"project":ctx,"analysis":st.session_state.analysis,"scenario":st.session_state.last,"previous":st.session_state.previous}
    st.download_button("تنزيل سجل التجربة JSON",json.dumps(record,ensure_ascii=False,indent=2),"Scenario_Lab_Research_Log.json","application/json")
