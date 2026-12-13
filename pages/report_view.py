
import pandas as pd
import streamlit as st


def render_maf_f054_report(doc_type: str, doc: dict, event_title: str, area: str, linea: str, equipment: str, criticality: str, actions_rows, uploaded_files=None):
    st.markdown("---")
    st.markdown(f"### 📋 REPORTE COMPLETO {doc_type} - FORMATO MAF-F-054 / MAN-F-054")

    st.markdown("#### 1. Participantes y Datos Generales")
    st.write(f"• **Evento / Título:** {event_title} | **Criticidad:** {criticality}")
    st.write(f"• **Líder:** {doc.get('leader', '')} | **Participantes:** {doc.get('participants', '')}")
    st.write(f"• **Área / Línea / Equipo:** {area} | {linea} | {equipment}")

    st.markdown("#### 2. Descripción del Problema Inicial")
    st.write(doc.get("initial_problem") or doc.get("technical_description", ""))

    st.markdown("#### 3. ¿Qué? (Contexto, Tarea que Falló y Condición Esperada)")
    st.write(f"• **¿Qué se vio o pasó?:** {doc.get('what_happened', '')}")
    st.write(f"• **Tarea que falló:** {doc.get('failed_task', '')}")
    st.write(f"• **Qué debió haber pasado:** {doc.get('expected_condition', '')}")
    if doc_type == "AFA":
        st.write(f"• **Modo de falla / Efecto / Consecuencia:** {doc.get('failure_mode', '')} | {doc.get('effect', '')} | {doc.get('consequence', '')}")

    st.markdown("#### 4. Cómo Ocurre el Problema, Alcance y Flujos")
    st.write(f"• **¿Cómo ocurrió el problema?:** {doc.get('how_happened', '')}")
    st.write(f"• **Alcance, flujos (proceso, información, materiales) y bosquejos:** {doc.get('scope_and_flows', '')}")
    st.write(f"• **¿Cómo se ejecutó el trabajo?:** {doc.get('work_execution', '')}")

    st.markdown("#### 5. Enfoque del Problema (5W + 2H)")
    c1, c2 = st.columns(2)
    with c1:
        st.write(f"• **5.1 ¿Quién? (Originó / Detectó / A quién no le pasó):** {doc.get('who_originated', '')} / {doc.get('who_detected', '')} / {doc.get('who_unaffected', '')}")
        st.write(f"• **5.2 ¿Cuánto? (Pérdida / Frecuencia y extensión / Monto):** {doc.get('how_much_loss', '')} | {doc.get('frequency_damage', '')} | {doc.get('cost_impact', '')}")
    with c2:
        st.write(f"• **5.3 ¿Dónde nace exactamente?:** {doc.get('where_located', '')}")
        st.write(f"• **5.4 ¿Cuándo inició?:** {doc.get('when_started', '')}")
        st.write(f"• **5.5 ¿Cuál? (Materiales / Marcas, formatos, producto):** {doc.get('which_materials', '')} | {doc.get('product_format_brand', '')}")

    st.markdown("#### 6. Descripción del Problema Enfocado")
    st.info(doc.get("problem_definition", ""))

    st.markdown("#### 7. Acciones Inmediatas y Plan de Acción (MAF-F-054)")
    st.write(f"• **Acción inmediata de corrección/contención:** {doc.get('immediate_action', '')}")
    if actions_rows:
        st.dataframe(pd.DataFrame([dict(a) for a in actions_rows]), use_container_width=True)

    st.markdown("#### 8. Análisis de los 5 Porqués y Determinación de Causas")
    for idx in range(1, 6):
        st.write(f"{idx}. **¿Por qué {idx}?:** {doc.get(f'why_{idx}', '')}")
    st.write(f"• **Causa Física:** {doc.get('physical_cause', '')}")
    st.write(f"• **Causa Contribuyente:** {doc.get('contributor_cause', '')}")
    st.write(f"• **Causa Raíz Sistémica:** {doc.get('root_cause', '')}")

    if uploaded_files:
        st.markdown("#### 📎 Evidencias Adjuntas")
        for uf in uploaded_files:
            if uf.type and uf.type.startswith("image/"):
                st.image(uf, caption=uf.name, use_container_width=True)
            else:
                st.write(f"• Archivo adjunto: {uf.name}")
    elif doc.get("attachments_info"):
        st.markdown("#### 📎 Evidencias Registradas")
        st.text(doc.get("attachments_info"))
