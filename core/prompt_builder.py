class PromptBuilder:
    """Constructor especializado de prompts industriales bajo formato MAF-F-054 / MAN-F-054."""

    @staticmethod
    def build_acr_prompt(
        title: str,
        area: str,
        linea: str,
        equipment: str,
        criticality: str,
        description: str,
        leader: str = "",
        participants: str = "",
        attachments_text: str = "",
    ) -> str:
        attachment_section = (
            f"\nEVIDENCIAS Y DOCUMENTOS ADJUNTOS:\n{attachments_text}\n"
            if attachments_text
            else "\nEVIDENCIAS ADJUNTAS: Ninguna adjuntada en el registro inicial.\n"
        )
        return f"""
Actúa como un equipo multidisciplinario senior de Ingeniería de Confiabilidad, Mantenimiento Industrial y Seguridad Operacional (Especialista RCA/ACR Senior, Reliability Engineer y Gerente de Confiabilidad).
Analiza EXCLUSIVAMENTE el problema real descrito en este caso. PROHIBIDO copiar ejemplos anteriores o problemas distintos al reportado.
Redacta con rigor técnico, claridad y vocabulario corporativo formal siguiendo el formato MAF-F-054 / MAN-F-054.

DATOS DEL EVENTO:
- Título del Evento: {title}
- Área / Planta: {area}
- Línea / Sistema: {linea or 'No especificada'}
- Equipo / Tag / Activo: {equipment or 'No especificado'}
- Criticidad: {criticality}
- Líder del Análisis: {leader or 'Ing. Confiabilidad'}
- Participantes: {participants or 'Equipo de Mantenimiento, Operaciones y Seguridad'}
- Descripción del Problema Inicial (tal como se reportó): {description}
{attachment_section}

COMPLETA TODOS LOS PUNTOS DEL FORMATO MAF-F-054 / MAN-F-054:
1. Participantes (líder y roles/participantes).
2. Descripción del problema inicial (síntesis limpia y formal del reporte inicial).
3. ¿Qué? (¿Qué se vio o pasó?, contexto, tarea que falló y qué debió haber pasado según condición nominal).
4. Cómo ocurre y alcance (flujos de proceso, información, materiales/bosquejo de observación, cómo ocurrió el problema y cómo se ejecutó el trabajo).
5. Enfoque del problema:
   5.1 ¿Quién? (quién originó, quién detectó el problema, a quién no le pasó el problema).
   5.2 ¿Cuánto? (frecuencia con que ocurre la pérdida, extensión del daño y monto/impacto económico o de producción).
   5.3 ¿Dónde? (punto exacto donde nace el problema).
   5.4 ¿Cuándo? (cuándo inició el problema y bajo qué condición/turno/modo).
   5.5 ¿Cuál? (marcas, formatos, producto terminado o intermedio, materiales/insumos involucrados).
6. Descripción del problema enfocado (integrando 5W + 2H de forma precisa y delimitada).
7. Acción inmediata y plan de acción (acción de corrección/contención inmediata con Acción, Responsable, Fecha, Estado, más acciones Correctiva, Preventiva y de Causa Raíz).
8. Análisis de los 5 Porqués (5 niveles técnicos encadenados sin culpar superficialmente a error humano).
9. Determinación de causas (Causa Física, Causa Contribuyente y Causa Raíz Sistémica).

RESPONDE EXCLUSIVAMENTE EN FORMATO JSON VÁLIDO CON LAS SIGUIENTES CLAVES:
{{
    "participantes": "...",
    "problema_inicial": "...",
    "que_paso": "...",
    "tarea_que_fallo": "...",
    "que_debio_pasar": "...",
    "como_ocurrio": "...",
    "alcance_y_flujos": "...",
    "ejecucion_trabajo": "...",
    "quien_origino": "...",
    "quien_detecto": "...",
    "a_quien_no_le_paso": "...",
    "cuanto_perdida": "...",
    "frecuencia_y_extension": "...",
    "monto_impacto": "...",
    "cual_material": "...",
    "marcas_formatos_producto": "...",
    "donde_nacimiento": "...",
    "cuando_inicio": "...",
    "problema_enfocado": "...",
    "accion_inmediata": "...",
    "porque1": "...",
    "porque2": "...",
    "porque3": "...",
    "porque4": "...",
    "porque5": "...",
    "causa_fisica": "...",
    "causa_contribuyente": "...",
    "causa_raiz": "...",
    "acciones": [
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "{criticality}",
            "fecha": "2026-12-20",
            "estado": "Pendiente",
            "tipo": "Inmediata"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "{criticality}",
            "fecha": "2026-12-27",
            "estado": "Pendiente",
            "tipo": "Correctiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "Alta",
            "fecha": "2027-01-10",
            "estado": "Pendiente",
            "tipo": "Preventiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "Alta",
            "fecha": "2027-01-24",
            "estado": "Pendiente",
            "tipo": "Causa Raíz"
        }}
    ]
}}
"""

    @staticmethod
    def build_afa_prompt(
        title: str,
        area: str,
        linea: str,
        equipment: str,
        criticality: str,
        description: str,
        leader: str = "",
        participants: str = "",
        attachments_text: str = "",
    ) -> str:
        attachment_section = (
            f"\nEVIDENCIAS Y DOCUMENTOS ADJUNTOS:\n{attachments_text}\n"
            if attachments_text
            else "\nEVIDENCIAS ADJUNTAS: Ninguna adjuntada en el registro inicial.\n"
        )
        return f"""
Actúa como un Especialista Senior en Análisis de Fallas (AFA / FMEA) y Reliability Engineer.
Analiza EXCLUSIVAMENTE el modo de falla y síntomas descritos en este caso. PROHIBIDO copiar problemas de otros ejemplos o eventos previos.
Completa el análisis técnico bajo el formato MAF-F-054 / MAN-F-054 incluyendo todos los puntos de Participantes, Problema Inicial, ¿Qué? (contexto, tarea que falló, qué debió pasar), Cómo ocurre y alcance (flujos, cómo se ejecutó el trabajo), Enfoque 5W+2H (5.1 Quién originó/detectó/a quién no le pasó, 5.2 Cuánto/frecuencia/extensión/monto, 5.3 Dónde nace, 5.4 Cuándo inició, 5.5 Cuál/marcas/formatos/producto/materiales), Problema Enfocado, Acciones Inmediatas y Plan de Acción, 5 Porqués y Determinación de Causas.

DATOS DE LA FALLA:
- Título del AFA: {title}
- Área / Sistema: {area}
- Línea / Proceso: {linea or 'No especificada'}
- Equipo / Componente / Tag: {equipment or 'No especificado'}
- Criticidad: {criticality}
- Líder del AFA: {leader or 'Especialista en Confiabilidad'}
- Participantes: {participants or 'Equipo Multidisciplinario de Mantenimiento y Operaciones'}
- Descripción del Modo de Falla y Síntomas Observados: {description}
{attachment_section}

RESPONDE EXCLUSIVAMENTE EN FORMATO JSON VÁLIDO CON LAS SIGUIENTES CLAVES:
{{
    "participantes": "...",
    "problema_inicial": "...",
    "que_paso": "...",
    "tarea_que_fallo": "...",
    "que_debio_pasar": "...",
    "como_ocurrio": "...",
    "alcance_y_flujos": "...",
    "ejecucion_trabajo": "...",
    "quien_origino": "...",
    "quien_detecto": "...",
    "a_quien_no_le_paso": "...",
    "cuanto_perdida": "...",
    "frecuencia_y_extension": "...",
    "monto_impacto": "...",
    "cual_material": "...",
    "marcas_formatos_producto": "...",
    "donde_nacimiento": "...",
    "cuando_inicio": "...",
    "problema_enfocado": "...",
    "accion_inmediata": "...",
    "modo_falla": "...",
    "efecto": "...",
    "consecuencia": "...",
    "porque1": "...",
    "porque2": "...",
    "porque3": "...",
    "porque4": "...",
    "porque5": "...",
    "causa_fisica": "...",
    "causa_contribuyente": "...",
    "causa_raiz": "...",
    "acciones": [
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "{criticality}",
            "fecha": "2026-12-20",
            "estado": "Pendiente",
            "tipo": "Inmediata"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "{criticality}",
            "fecha": "2026-12-27",
            "estado": "Pendiente",
            "tipo": "Correctiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "Alta",
            "fecha": "2027-01-10",
            "estado": "Pendiente",
            "tipo": "Preventiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "...",
            "prioridad": "Alta",
            "fecha": "2027-01-24",
            "estado": "Pendiente",
            "tipo": "Causa Raíz"
        }}
    ]
}}
"""
