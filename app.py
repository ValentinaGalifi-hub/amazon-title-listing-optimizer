import streamlit as st

from title_optimizer.excel_processor import process_workbook

st.set_page_config(page_title="Amazon Title & Listing Optimizer", page_icon="📦")

st.title("📦 Amazon Title & Listing Optimizer")
st.markdown(
    "Carica il file **Report Offerte per Categoria** (.xlsx o .xlsm). L'app "
    "aggiorna automaticamente, nel foglio **Modello**, le colonne **Nome "
    "dell'articolo** (max 75 caratteri) e **Caratteristiche principali "
    "articolo** (max 125 caratteri) in linea con le nuove regole Amazon "
    "valide dal 27 luglio 2026. Tutto il resto del file resta identico."
)

uploaded_file = st.file_uploader("File Excel (.xlsx o .xlsm)", type=["xlsx", "xlsm"])

if uploaded_file is not None:
    if st.button("Elabora file", type="primary"):
        with st.spinner("Elaborazione in corso..."):
            is_macro_enabled = uploaded_file.name.lower().endswith(".xlsm")
            try:
                output_bytes, summary = process_workbook(
                    uploaded_file, keep_vba=is_macro_enabled
                )
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.success(
                    f"Fatto! Righe analizzate: {summary['rows_scanned']} — "
                    f"aggiornate: {summary['rows_updated']} — "
                    f"già conformi (non modificate): {summary['rows_unchanged']}"
                )
                extension = "xlsm" if is_macro_enabled else "xlsx"
                mime = (
                    "application/vnd.ms-excel.sheet.macroEnabled.12"
                    if is_macro_enabled
                    else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
                out_name = uploaded_file.name.rsplit(".", 1)[0] + f"_ottimizzato.{extension}"
                st.download_button(
                    "⬇️ Scarica file aggiornato",
                    data=output_bytes,
                    file_name=out_name,
                    mime=mime,
                )
