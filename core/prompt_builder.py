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
Actúa como un Especialista Senior en Confiabilidad Industrial y Mantenimiento (ACR, AFA y 5 Porqués) bajo el estándar MAN-F-054 / MAF-F-054.
Analiza EXCLUSIVAMENTE el evento indicado. Redacta cada campo de forma concisa, técnica y específica (máximo 2-3 líneas por campo), SIN copiar párrafos largos repetidos ni mezclar roles/participantes dentro de los síntomas o causas.

DATOS DEL EVENTO:
- Título del Evento: {title}
- Área: {area}
- Línea / Planta: {linea or 'No especificada'}
- Equipo / Tag: {equipment or 'No especificado'}
- Criticidad: {criticality}
- Líder de Análisis: {leader or 'Especialista en Confiabilidad'}
- Participantes: {participants or 'Equipo Multidisciplinario de Mantenimiento y Operaciones'}
- Descripción del Problema Inicial: {description}
{attachment_section}

RESPONDE EXCLUSIVAMENTE EN JSON VÁLIDO CON LAS CLAVES DEL FORMATO MAN-F-054:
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
            "responsable": "Supervisor de Operaciones",
            "prioridad": "{criticality}",
            "fecha": "2026-12-15",
            "estado": "Pendiente",
            "tipo": "Inmediata"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "Ing. de Mantenimiento",
            "prioridad": "{criticality}",
            "fecha": "2026-12-20",
            "estado": "Pendiente",
            "tipo": "Correctiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "Especialista en Confiabilidad",
            "prioridad": "Alta",
            "fecha": "2027-01-05",
            "estado": "Pendiente",
            "tipo": "Preventiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "Jefatura de Mantenimiento",
            "prioridad": "Alta",
            "fecha": "2027-01-20",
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
Actúa como un Especialista Senior en Análisis de Fallas (AFA) y Confiabilidad Industrial bajo el estándar MAN-F-054 / MAF-F-054.
Analiza EXCLUSIVAMENTE el modo de falla y síntomas indicados. Redacta cada campo de forma concisa, técnica y específica (máximo 2-3 líneas por campo), SIN repetir bloques largos ni mezclar participantes dentro de los campos técnicos.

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

RESPONDE EXCLUSIVAMENTE EN JSON VÁLIDO CON LAS CLAVES DEL FORMATO MAN-F-054:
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
            "responsable": "Supervisor de Operaciones",
            "prioridad": "{criticality}",
            "fecha": "2026-12-15",
            "estado": "Pendiente",
            "tipo": "Inmediata"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "Ing. de Mantenimiento",
            "prioridad": "{criticality}",
            "fecha": "2026-12-20",
            "estado": "Pendiente",
            "tipo": "Correctiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "Especialista en Confiabilidad",
            "prioridad": "Alta",
            "fecha": "2027-01-05",
            "estado": "Pendiente",
            "tipo": "Preventiva"
        }},
        {{
            "accion": "...",
            "objetivo": "...",
            "responsable": "Jefatura de Mantenimiento",
            "prioridad": "Alta",
            "fecha": "2027-01-20",
            "estado": "Pendiente",
            "tipo": "Causa Raíz"
        }}
    ]
}}
"""
