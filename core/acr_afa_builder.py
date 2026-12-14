import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


@dataclass
class AccionPlan:
    accion: str
    objetivo: str
    responsable: str
    prioridad: str
    fecha_compromiso: str
    estado: str = "Pendiente"


@dataclass
class ReporteACRAFA:
    codigo_formato: str
    titulo_evento: str
    fecha: str
    area: str
    linea_planta: str
    equipo_tag: str
    lider_analisis: str
    criticidad: str
    participantes: str
    # 1. 5W+2H
    que_paso: str
    como_ocurrio: str
    quien_detecto: str
    cuanto_impacto: str
    cual_material_componente: str
    donde_cuando_inicio: str
    accion_inmediata: str
    # 2. 5 Porqués
    por_que_1: str
    por_que_2: str
    por_que_3: str
    por_que_4: str
    por_que_5_raiz: str
    # 3. Causas
    causa_fisica_directa: str
    causa_contribuyente: str
    causa_raiz_sistemica: str
    # 4. Plan de acción
    plan_accion: list[AccionPlan]


def limpiar_texto_ruido(texto: str) -> str:
    """Elimina artefactos de OCR, saludos repetitivos y espacios duplicados."""
    if not texto:
        return ""
    t = texto.replace("\r\n", "\n").replace("\r", "\n")
    # Corrige cortes típicos como 'stimados,' -> 'Estimados,'
    t = re.sub(r"\bstimados,\s*", "Estimados, ", t, flags=re.IGNORECASE)
    # Elimina saludos formales que no aportan al análisis técnico
    t = re.sub(
        r"(Estimados,\s*)?Por medio del presente informo que\s+",
        "",
        t,
        flags=re.IGNORECASE,
    )
    # Normaliza typos comunes del texto fuente
    t = t.replace("Mantenimeinto", "Mantenimiento")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def extraer_datos_clave(texto_crudo: str) -> dict:
    """Extrae elementos puntuales del reporte de avería para evitar copiar el bloque entero."""
    limpio = limpiar_texto_ruido(texto_crudo)

    equipo_match = re.search(r"\b(230[-_]3)\b", limpio)
    equipo = equipo_match.group(1).replace("_", "-") if equipo_match else "230-3"

    averia_match = re.search(r"Aver[íi]a\s*(?:N°|No\.?)?\s*(\d+)", limpio, re.IGNORECASE)
    averia = averia_match.group(1) if averia_match else "N/R"

    tiene_ruido = bool(re.search(r"ruido anormal|ruido", limpio, re.IGNORECASE))
    tiene_termico = bool(re.search(r"disparo del t[ée]rmico|protecci[óo]n t[ée]rmica", limpio, re.IGNORECASE))
    saturacion = bool(re.search(r"saturaci[óo]n del tambor porta filtro|elemento filtrante", limpio, re.IGNORECASE))

    return {
        "equipo": equipo,
        "averia": averia,
        "tiene_ruido": tiene_ruido,
        "tiene_termico": tiene_termico,
        "saturacion": saturacion,
        "limpio": limpio,
    }


def construir_acr_afa(
    texto_informe: str,
    fecha: str = "2026-12-13",
    area: str = "Mantenimiento",
    linea_planta: str = "Retardos",
    equipo_tag: str = "230_3",
    lider_analisis: str = "Especialista en Confiabilidad",
    criticidad: str = "Alta",
    participantes: str = "Ing. de Mantenimiento, Supervisor de Operaciones, Técnico Mecánico",
) -> ReporteACRAFA:
    """Genera un ACR/AFA conciso, no repetitivo y coherente de principio a fin."""
    info = extraer_datos_clave(texto_informe)
    eq = info["equipo"]
    av = info["averia"]

    # 1. 5W+2H (cada campo responde estrictamente a su pregunta)
    que_paso = (
        f"Ruido anormal en el sistema de extracción de polvos del equipo {eq} durante la operación, "
        f"seguido de disparo de protección térmica en prueba operativa (Avería N° {av})."
    )
    como_ocurrio = (
        "Durante la operación se reportó ruido anormal; en la inspección inicial se revisaron fajas de transmisión "
        "de la bomba y mangueras corrugadas sin hallar la causa raíz. Al ejecutar prueba de funcionamiento saltó el térmico "
        "y persistió un ruido leve; posteriormente se identificó saturación del tambor porta filtro y del elemento filtrante."
    )
    quien_detecto = "Personal de operación y técnicos de mantenimiento de turno."
    cuanto_impacto = (
        f"Criticidad {criticidad}: detención del sistema de extracción de polvos, entrega del equipo a Mantenimiento "
        f"y paralización/retraso operativo pendiente de limpieza y validación (Avería N° {av})."
    )
    cual_material_componente = (
        "Sistema de extracción de polvos: tambor porta filtro, elemento filtrante saturado, "
        "fajas de transmisión de bomba, mangueras corrugadas y protección térmica."
    )
    donde_cuando_inicio = f"Equipo {eq} (Línea/Planta: {linea_planta}), al iniciarse/manifestarse la condición durante la operación del turno."
    accion_inmediata = (
        f"Mantener el equipo {eq} en condición segura (bloqueo/verificación), ejecutar limpieza del tambor porta filtro "
        "y del elemento filtrante, y validar corriente/temperatura del motor antes de liberar a producción."
    )

    # 2. 5 Porqués (cadena causal específica del caso, sin repetir el párrafo entero)
    por_que_1 = "Porque se produjo disparo de protección térmica y ruido anormal en el sistema de extracción de polvos."
    por_que_2 = "Porque el tambor porta filtro y el elemento filtrante estaban saturados, restringiendo el flujo de aire y exigiendo al sistema."
    por_que_3 = "Porque la acumulación de polvo superó la capacidad de filtrado antes de la siguiente limpieza o cambio programado."
    por_que_4 = "Porque la frecuencia actual de limpieza/cambio del elemento filtrante y los criterios de inspección no consideran la carga real de polvo del turno."
    por_que_5 = "Porque falta estandarizar una pauta preventiva basada en condición/frecuencia ajustada y verificación de eficacia en Mantenimiento."

    # 3. Causas (claras, diferenciadas y sin copiar bloques largos)
    causa_fisica = (
        "Saturación del tambor porta filtro y del elemento filtrante en el sistema de extracción de polvos, "
        "asociada al disparo de protección térmica y ruido residual en el equipo."
    )
    causa_contribuyente = (
        "Frecuencia insuficiente de limpieza/reemplazo del elemento filtrante frente a la generación de polvo "
        "y ausencia de diagnóstico concluyente durante la inspección visual inicial de fajas y mangueras."
    )
    causa_sistemica = (
        "Criterios preventivos y de verificación periódica no estandarizados para controlar la saturación filtrante "
        "y validar el cierre efectivo de la falla en el sistema de extracción."
    )

    # 4. Plan de acción (acciones concretas, sin texto repetido)
    plan = [
        AccionPlan(
            accion=f"Bloquear equipo {eq}, verificar seguridad y realizar limpieza profunda del tambor porta filtro y elemento filtrante.",
            objetivo="Eliminar saturación y estabilizar el sistema de forma segura.",
            responsable="Supervisor de Operaciones / Técnico Mecánico",
            prioridad=criticidad,
            fecha_compromiso="2026-12-15",
        ),
        AccionPlan(
            accion=f"Inspeccionar rodamientos, fajas, acoples y corriente/térmico del extractor en {eq}; ejecutar prueba en vacío y con carga.",
            objetivo="Confirmar ausencia de ruido anormal y validar parámetros eléctricos/mecánicos.",
            responsable="Ing. de Mantenimiento",
            prioridad=criticidad,
            fecha_compromiso="2026-12-20",
        ),
        AccionPlan(
            accion="Reevaluar y actualizar la frecuencia de cambio/limpieza del elemento filtrante y criterios de aceptación en el plan preventivo.",
            objetivo="Prevenir recurrencia por saturación prematura.",
            responsable="Ing. de Mantenimiento / Confiabilidad",
            prioridad=criticidad,
            fecha_compromiso="2027-01-05",
        ),
        AccionPlan(
            accion="Auditar el cumplimiento de las acciones y verificar en campo la eficacia de los controles preventivos implementados.",
            objetivo="Asegurar sostenibilidad y cierre formal del ACR/AFA.",
            responsable="Jefatura de Mantenimiento",
            prioridad=criticidad,
            fecha_compromiso="2027-01-20",
        ),
    ]

    return ReporteACRAFA(
        codigo_formato="MAN-F-054",
        titulo_evento=f"Ruido anormal y disparo térmico en extracción de polvos ({eq})",
        fecha=fecha,
        area=area,
        linea_planta=linea_planta,
        equipo_tag=equipo_tag,
        lider_analisis=lider_analisis,
        criticidad=criticidad,
        participantes=participantes,
        que_paso=que_paso,
        como_ocurrio=como_ocurrio,
        quien_detecto=quien_detecto,
        cuanto_impacto=cuanto_impacto,
        cual_material_componente=cual_material_componente,
        donde_cuando_inicio=donde_cuando_inicio,
        accion_inmediata=accion_inmediata,
        por_que_1=por_que_1,
        por_que_2=por_que_2,
        por_que_3=por_que_3,
        por_que_4=por_que_4,
        por_que_5_raiz=por_que_5,
        causa_fisica_directa=causa_fisica,
        causa_contribuyente=causa_contribuyente,
        causa_raiz_sistemica=causa_sistemica,
        plan_accion=plan,
    )


def exportar_json(reporte: ReporteACRAFA, ruta_salida: Path) -> None:
    payload = asdict(reporte)
    ruta_salida.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def exportar_docx(reporte: ReporteACRAFA, ruta_salida: Path) -> None:
    if not DOCX_AVAILABLE:
        raise RuntimeError("python-docx no está instalado.")

    doc = Document()
    doc.add_heading(f"ESTÁNDAR {reporte.codigo_formato}: ANÁLISIS DE CAUSA RAÍZ & FALLAS (ACR / AFA)", level=1)

    # Cabecera
    t_cab = doc.add_table(rows=5, cols=4)
    cab_data = [
        ("Título del Evento", reporte.titulo_evento, "Fecha", reporte.fecha),
        ("Área", reporte.area, "Línea / Planta", reporte.linea_planta),
        ("Equipo / Tag", reporte.equipo_tag, "Líder de Análisis", reporte.lider_analisis),
        ("Criticidad", reporte.criticidad, "Participantes", reporte.participantes),
    ]
    for idx, (k1, v1, k2, v2) in enumerate(cab_data):
        row = t_cab.rows[idx].cells
        row[0].text = k1
        row[1].text = v1
        row[2].text = k2
        row[3].text = v2

    # 1. 5W+2H
    doc.add_heading("1. Descripción del Problema y Enfoque 5W+2H", level=2)
    w_rows = [
        ("¿Qué pasó? (Contexto)", reporte.que_paso),
        ("¿Cómo ocurrió?", reporte.como_ocurrio),
        ("¿Quién detectó?", reporte.quien_detecto),
        ("¿Cuánto (Pérdida/Impacto)?", reporte.cuanto_impacto),
        ("¿Cuál material/componente?", reporte.cual_material_componente),
        ("¿Dónde / Cuándo inició?", reporte.donde_cuando_inicio),
        ("Acción Inmediata (Contención)", reporte.accion_inmediata),
    ]
    t_5w = doc.add_table(rows=len(w_rows), cols=2)
    for i, (campo, valor) in enumerate(w_rows):
        t_5w.rows[i].cells[0].text = campo
        t_5w.rows[i].cells[1].text = valor

    # 2. 5 Porqués
    doc.add_heading("2. Análisis de los 5 Porqués", level=2)
    pq_rows = [
        ("¿Por qué 1?", reporte.por_que_1),
        ("¿Por qué 2?", reporte.por_que_2),
        ("¿Por qué 3?", reporte.por_que_3),
        ("¿Por qué 4?", reporte.por_que_4),
        ("¿Por qué 5 (Raíz)?", reporte.por_que_5_raiz),
    ]
    t_pq = doc.add_table(rows=len(pq_rows), cols=2)
    for i, (preg, resp) in enumerate(pq_rows):
        t_pq.rows[i].cells[0].text = preg
        t_pq.rows[i].cells[1].text = resp

    # 3. Causas
    doc.add_heading("3. Conclusiones y Determinación de Causas", level=2)
    c_rows = [
        ("Causa Física / Directa", reporte.causa_fisica_directa),
        ("Causa Contribuyente", reporte.causa_contribuyente),
        ("Causa Raíz Sistémica", reporte.causa_raiz_sistemica),
    ]
    t_c = doc.add_table(rows=len(c_rows), cols=2)
    for i, (c_tipo, c_desc) in enumerate(c_rows):
        t_c.rows[i].cells[0].text = c_tipo
        t_c.rows[i].cells[1].text = c_desc

    # 4. Plan de Acción
    doc.add_heading("4. Plan de Acción y Seguimiento", level=2)
    headers = ["Acción", "Objetivo", "Responsable", "Prioridad", "Fecha Compromiso", "Estado"]
    t_pa = doc.add_table(rows=len(reporte.plan_accion) + 1, cols=len(headers))
    for col_idx, h in enumerate(headers):
        t_pa.rows[0].cells[col_idx].text = h

    for r_idx, item in enumerate(reporte.plan_accion, start=1):
        vals = [
            item.accion,
            item.objetivo,
            item.responsable,
            item.prioridad,
            item.fecha_compromiso,
            item.estado,
        ]
        for c_idx, val in enumerate(vals):
            t_pa.rows[r_idx].cells[c_idx].text = val

    doc.save(str(ruta_salida))


if __name__ == "__main__":
    texto_origen = """
    stimados, Por medio del presente informo que la máquina 230-3 presentó un ruido anormal en el sistema de
    extracción de polvos durante la operación. Ante esta condición, se solicitó la evaluación de los técnicos de
    mantenimiento de turno, quienes realizaron una inspección inicial enfocada en los componentes asociados al
    sistema, verificando: Estado y condición de las fajas de transmisión de la bomba. Integridad de las mangueras
    corrugadas del sistema de extracción de polvos. Posteriormente, como parte de la evaluación, se efectuó una
    prueba de funcionamiento del equipo; sin embargo, durante la misma se produjo el disparo del térmico,
    ocasionando la detención del sistema. Avería N° 120287935 Hallazgos de Mantenimeinto: La falla del equipo se
    atribuye a la saturación del tambor porta filtro y del elemento filtrante. Se encuentra pendiente la limpieza
    del equipo para el reinicio de las operaciones. Asimismo, se recomienda reevaluar la frecuencia de cambio del
    elemento filtrante.
    """

    reporte = construir_acr_afa(texto_origen)
    salida_dir = Path("salida_acr_afa")
    salida_dir.mkdir(exist_ok=True)

    exportar_json(reporte, salida_dir / "acr_afa_230_3.json")
    print(f"JSON generado en: {salida_dir / 'acr_afa_230_3.json'}")

    if DOCX_AVAILABLE:
        exportar_docx(reporte, salida_dir / "acr_afa_230_3.docx")
        print(f"DOCX generado en: {salida_dir / 'acr_afa_230_3.docx'}")
    else:
        print("Nota: instala 'python-docx' para generar el archivo .docx directamente.")
