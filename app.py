import streamlit as st
import pdfplumber
import os
import re
import zipfile
import io

st.set_page_config(page_title="Οργανωτής Εξετάσεων (Cloud)", page_icon="📂")

st.title("📂 Οργανωτής Φακέλων Εξετάσεων")
st.info("Ανεβάστε το PDF και κατεβάστε τη δομή φακέλων σε αρχείο .zip")

uploaded_file = st.file_uploader("Επιλέξτε το αρχείο PDF", type="pdf")

if uploaded_file is not None:
    if st.button("🚀 Δημιουργία Δομής"):
        all_rows = []
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                table = page.extract_table()
                if table:
                    all_rows.extend(table)

        if all_rows:
            # Δημιουργία εικονικού αρχείου ZIP στη μνήμη
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
                
                for row in all_rows:
                    date_match = re.search(r'\d{2}/\d{2}/\d{4}', str(row))
                    if date_match:
                        date_str = date_match.group().replace("/", "-")
                        
                        subjects = []
                        for cell in row:
                            if cell and len(cell) > 5:
                                clean_name = cell.replace("\n", " ").strip()
                                if not re.search(r'\d{2}/\d{2}/\d{4}', clean_name) and not re.search(r'\d{2}:\d{2}', clean_name):
                                    subjects.append(clean_name)
                        
                        for subject in set(subjects):
                            # Δημιουργούμε κενό φάκελο μέσα στο ZIP προσθέτοντας ένα "/" στο τέλος
                            folder_path = f"2025-2026/{date_str}/{subject}/"
                            zip_file.writestr(folder_path, "")

            st.success("Η δομή δημιουργήθηκε!")
            
            # Κουμπί για κατέβασμα
            st.download_button(
                label="📥 Κατεβάστε το αρχείο .zip",
                data=zip_buffer.getvalue(),
                file_name="Exams_Structure_2025.zip",
                mime="application/zip"
            )