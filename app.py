import streamlit as st
import pandas as pd
from datetime import datetime
import barcode
from barcode.writer import ImageWriter
from io import BytesIO

# 1. إعدادات الصفحة
st.set_page_config(page_title="نظام إدارة المدرسة الذكي", layout="wide")

# 2. تهيئة قاعدة البيانات (بيانات تجريبية)
if 'students_db' not in st.session_state:
    st.session_state.students_db = pd.DataFrame({
        'الكود': ['101', '102', '103', '104'],
        'اسم الطالب': ['أحمد محمد', 'سارة محمود', 'ياسين علي', 'ليلى يوسف'],
        'الفصل': ['1/1', '1/1', '1/1', '1/2']
    })

if 'attendance_log' not in st.session_state:
    st.session_state.attendance_log = pd.DataFrame(columns=['الكود', 'الاسم', 'الوقت', 'التاريخ'])

# 3. القائمة الجانبية
st.sidebar.title("🏢 لوحة التحكم")
choice = st.sidebar.radio("انتقل إلى:", ["📸 تسجيل الحضور", "📝 رصد الدرجات", "📊 التقارير وطباعة الباركود"])

# --- القسم الأول: تسجيل الحضور بالباركود ---
if choice == "📸 تسجيل الحضور":
    st.header("📸 ماسح الباركود")
    st.info("ضع المؤشر في الخانة بالأسفل وابدأ المسح")
    barcode_input = st.text_input("انتظار المسح الضوئي...", key="barcode_reader")

    if barcode_input:
        student_match = st.session_state.students_db[st.session_state.students_db['الكود'] == barcode_input]
        if not student_match.empty:
            student_name = student_match.iloc[0]['اسم الطالب']
            now = datetime.now()
            new_entry = {'الكود': barcode_input, 'الاسم': student_name, 'الوقت': now.strftime("%H:%M:%S"), 'التاريخ': now.strftime("%Y-%m-%d")}
            
            # منع التكرار في نفس اليوم
            is_already_present = ((st.session_state.attendance_log['الكود'] == barcode_input) & 
                                 (st.session_state.attendance_log['التاريخ'] == new_entry['التاريخ'])).any()
            
            if not is_already_present:
                st.session_state.attendance_log = pd.concat([st.session_state.attendance_log, pd.DataFrame([new_entry])], ignore_index=True)
                st.success(f"✅ تم تسجيل حضور: {student_name}")
            else:
                st.warning(f"⚠️ الطالب {student_name} مسجل حضور بالفعل اليوم.")
        else:
            st.error("❌ الكود غير مسجل في النظام!")

# --- القسم الثاني: رصد الدرجات ---
elif choice == "📝 رصد الدرجات":
    st.header("📝 رصد الدرجات (نظام الـ 13 خانة)")
    edited_df = st.data_editor(st.session_state.students_db, use_container_width=True)
    if st.button("💾 حفظ التعديلات"):
        st.session_state.students_db = edited_df
        st.success("تم حفظ البيانات بنجاح!")

# --- القسم الثالث: التقارير وتوليد الباركود ---
else:
    st.header("📊 تقارير الحضور اليومية")
    st.dataframe(st.session_state.attendance_log, use_container_width=True)
    
    st.divider()
    st.header("🖨️ توليد باركود للطلاب")
    student_to_gen = st.selectbox("اختر اسم الطالب:", st.session_state.students_db['اسم الطالب'])
    
    if st.button("توليد صورة الباركود"):
        # جلب كود الطالب
        code = st.session_state.students_db[st.session_state.students_db['اسم الطالب'] == student_to_gen]['الكود'].values[0]
        
        # إنشاء الباركود
        EAN = barcode.get_barcode_class('code128')
        ean = EAN(str(code), writer=ImageWriter())
        
        # حفظ الصورة في الذاكرة
        rv = BytesIO()
        ean.write(rv)
        
        st.image(rv, caption=f"باركود الطالب: {student_to_gen} (كود: {code})")
        st.download_button("📥 تحميل صورة الباركود للطباعة", rv.getvalue(), file_name=f"barcode_{code}.png", mime="image/png")

