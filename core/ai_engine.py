import os
import json
import re
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class AIEngine:
    """Motor unificado de Inteligencia Artificial Industrial para ACR y AFA bajo formato MAF-F-054."""

    def __init__(
        self,
        provider: str = "Gemini Flash",
        api_key: str = "",
        model_name: str = "gemini-2.5-flash",
    ):
        self.provider = provider
        self.api_key = api_key
        self.model_name = model_name

    def _extract_field(self, prompt: str, label: str, default: str = "") -> str:
        pattern = rf"-\s*{re.escape(label)}:\s*(.+?)(?=\n-\s*[A-Za-zÁÉÍÓÚÑáéíóúñ /()+]+:|\nEVIDENCIAS|\nCOMPLETA|\nRESPONDE|$)"
        match = re.search(pattern, prompt, re.DOTALL)
        if not match:
            return default
        value = re.sub(r"\s+", " ", match.group(1)).strip()
        return value or default

    def _extract_block(self, prompt: str, start_header: str, end_header: str = "") -> str:
        if start_header not in prompt:
            return ""
        part = prompt.split(start_header, 1)[1]
        if end_header and end_header in part:
            part = part.split(end_header, 1)[0]
        return part.strip()

    def generate_response(self, prompt: str) -> Dict[str, Any]:
        try:
            if "Gemini" in self.provider:
                return self._call_gemini(prompt)
            elif "GPT" in self.provider or "Azure" in self.provider:
                return self._call_openai(prompt)
            else:
                return self._fallback_response(prompt)
        except Exception as e:
            logger.error(f"Error en AIEngine ({self.provider}/{self.model_name}): {e}")
            return self._fallback_response(prompt)

    def _call_gemini(self, prompt: str) -> Dict[str, Any]:
        key = (self.api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
        if not key:
            raise ValueError("No se ha configurado GEMINI_API_KEY.")
        import google.generativeai as genai

        genai.configure(api_key=key)
        model = genai.GenerativeModel(self.model_name or "gemini-2.5-flash")
        response = model.generate_content(prompt)
        text = (response.text or "").strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return json.loads(text.strip())

    def _call_openai(self, prompt: str) -> Dict[str, Any]:
        key = (
            self.api_key
            or os.getenv("AZURE_OPENAI_API_KEY")
            or os.getenv("OPENAI_API_KEY")
            or ""
        ).strip()
        if not key:
            raise ValueError("No se ha configurado OPENAI_API_KEY / AZURE_OPENAI_API_KEY.")
        from openai import OpenAI

        client = OpenAI(api_key=key)
        response = client.chat.completions.create(
            model=self.model_name or "gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Eres un ingeniero senior en confiabilidad industrial y mantenimiento (ACR, AFA y 5 Porqués) "
                        "bajo formato MAF-F-054. Redacta con rigor técnico, claridad y precisión; nunca confundas "
                        "participantes, equipos o síntomas. Responde exclusivamente en JSON válido."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        return json.loads(content)

    def _fallback_response(self, prompt: str) -> Dict[str, Any]:
        is_afa = "Título del AFA:" in prompt or "Descripción del Modo de Falla y Síntomas Observados:" in prompt
        title = self._extract_field(prompt, "Título del Evento", "") or self._extract_field(
            prompt, "Título del AFA", "Evento Operativo"
        )
        area = self._extract_field(prompt, "Área / Planta", "") or self._extract_field(
            prompt, "Área / Sistema", "Mantenimiento"
        )
        linea = self._extract_field(prompt, "Línea / Sistema", "") or self._extract_field(
            prompt, "Línea / Proceso", "Línea de Producción"
        )
        equipment = self._extract_field(prompt, "Equipo / Tag / Activo", "") or self._extract_field(
            prompt, "Equipo / Componente / Tag", "Equipo en evaluación"
        )
        criticality = self._extract_field(prompt, "Criticidad", "Alta")
        if criticality not in ("Alta", "Media", "Baja"):
            criticality = "Alta"
        leader = self._extract_field(prompt, "Líder del Análisis", "") or self._extract_field(
            prompt, "Líder del AFA", "Especialista en Confiabilidad"
        )
        participants = self._extract_field(
            prompt, "Participantes", "Ing. de Mantenimiento, Supervisor de Operaciones, Técnico Mecánico"
        )
        desc = (
            self._extract_field(prompt, "Descripción del Problema Inicial (tal como se reportó)", "")
            or self._extract_field(prompt, "Descripción del Modo de Falla y Síntomas Observados", "")
            or title
        )
        evidencias_raw = self._extract_block(
            prompt, "EVIDENCIAS Y DOCUMENTOS ADJUNTOS:", "COMPLETA TODOS LOS PUNTOS"
        ) or self._extract_block(prompt, "EVIDENCIAS Y DOCUMENTOS ADJUNTOS:", "RESPONDE EXCLUSIVAMENTE")

        clean_desc = desc.strip().rstrip(".")
        combined = f"{title.lower()} {clean_desc.lower()} {evidencias_raw.lower()}"

        if any(k in combined for k in ["vacío", "vacio", "succión", "succion", "bomba", "polvo", "powder", "retardo"]):
            fisica = (
                f"Operación anómala o pérdida de estabilidad acústica/mecánica en el sistema de vacío / succión asociado a "
                f"'{clean_desc}' en el activo {equipment} ({linea}), con posible arrastre de partículas/polvo, cavitación, "
                f"desgaste en elementos rotativos/sellos o variación de vacío."
            )
            p1 = f"Porque se presentó '{clean_desc}' durante la operación del sistema en {equipment} ({linea})."
            p2 = (
                "Porque el flujo/vacío o condición mecánica del conjunto (aspiración, filtración, holguras, lubricación "
                "o transmisión) operó fuera de su condición nominal."
            )
            p3 = (
                "Porque las inspecciones previas, mediciones de vacío/presión/vibración o limpieza/filtración no "
                "detectaron ni corrigieron oportunamente la desviación."
            )
            p4 = (
                "Porque los planes preventivos, umbrales de alarma/inspección o instructivos operativos no especifican "
                "controles de condición periódicos para este modo de falla."
            )
            p5 = (
                f"Porque el sistema de gestión de confiabilidad del área {area} requiere estandarizar controles de condición, "
                f"trazabilidad de evidencias y verificación preventiva en {equipment}."
            )
            contribuyente = (
                "Posible presencia de partículas/polvo en línea de succión, variación de presión/vacío o condiciones de "
                "operación/mantenimiento por validar en campo."
            )
            raiz = (
                f"Ausencia de estándares de control de condición preventiva, criterios de aceptación medibles y verificación "
                f"periódica en el sistema gestionado por {area} para {equipment}."
            )
            accion_inm = (
                f"Detener/aislar de forma segura el equipo {equipment} si el síntoma se agrava, verificar vacío/presión y "
                f"ruido/temperatura en campo, revisar líneas de succión/filtros y registrar el estado de seguridad."
            )
            materiales = f"Conjunto de bomba de vacío, líneas de succión, filtros/trampas de polvo y elementos de transmisión en {equipment}."
        else:
            fisica = (
                f"Manifestación física/operativa '{clean_desc}' identificada en el equipo {equipment} dentro de {linea} "
                f"({area}), asociada a desviación de parámetros, desgaste, desajuste o degradación funcional."
            )
            p1 = f"Porque se evidenció '{clean_desc}' en {equipment} ({linea}) durante la operación."
            p2 = "Porque existió una desviación física, mecánica, eléctrica, de ajuste o de proceso en el componente o subsistema."
            p3 = "Porque los controles preventivos y de inspección vigentes no contuvieron o alertaron la condición a tiempo."
            p4 = "Porque los procedimientos operativos o pautas de mantenimiento preventivo carecen de criterios de verificación específicos."
            p5 = f"Porque la gestión de confiabilidad y estandarización de {area} necesita reforzar controles preventivos y auditoría de eficacia."
            contribuyente = "Condiciones operativas del turno, parámetros de proceso o ejecución de mantenimiento a verificar con evidencia."
            raiz = f"Deficiencia sistémica en estándares de control preventivo, inspección y trazabilidad aplicables a {equipment} en {area}."
            accion_inm = (
                f"Asegurar condiciones de seguridad en {equipment} ({linea}), aplicar contención inmediata ante '{clean_desc}' "
                f"y documentar estado operativo."
            )
            materiales = f"Componentes, subconjuntos e insumos operativos vinculados a {equipment} en {linea}."

        ev_note = ""
        if evidencias_raw and "Ninguna adjuntada" not in evidencias_raw:
            ev_lines = [ln.strip() for ln in evidencias_raw.splitlines() if ln.strip() and not ln.strip().startswith("--- Archivo Adjunto:")]
            ev_files = [ln.split("--- Archivo Adjunto:")[1].replace("---", "").strip() for ln in evidencias_raw.splitlines() if "--- Archivo Adjunto:" in ln]
            if ev_files:
                ev_note = f" Adjuntos registrados: {', '.join(ev_files)}."
            if ev_lines:
                ev_note += f" Detalle técnico adjunto: {' '.join(ev_lines)[:400]}."

        return {
            "participantes": f"Líder: {leader} | Participantes: {participants}",
            "problema_inicial": (
                f"En el área de {area}, línea/proceso '{linea}' y equipo/tag '{equipment}', se reportó: '{clean_desc}'.{ev_note}"
            ),
            "que_paso": (
                f"Se reportó el evento '{title}' en {equipment} ({linea}), evidenciándose: {clean_desc}.{ev_note}"
            ),
            "tarea_que_fallo": f"Operación continua y estable del equipo/sistema {equipment} en {linea} bajo parámetros normales.",
            "que_debio_pasar": (
                f"El equipo {equipment} debía operar de forma estable y silenciosa/nominal dentro de sus rangos de diseño "
                f"y seguridad sin presentar '{clean_desc}'."
            ),
            "como_ocurrio": (
                f"Durante la ejecución del proceso en {linea}, el equipo {equipment} presentó '{clean_desc}', requiriendo "
                f"evaluación técnica para determinar si el origen es mecánico, de proceso, de flujo/vacío o de ajuste."
            ),
            "alcance_y_flujos": (
                f"Alcance circunscrito a {equipment} en {linea} ({area}). Se debe contrastar el flujo de proceso/materiales, "
                f"flujo de energía/vacío/señales y secuencia de operación junto con fotos, mediciones o planos adjuntos."
            ),
            "ejecucion_trabajo": (
                f"La operación e intervención en {equipment} se evaluará frente al instructivo de operación y pauta de "
                f"mantenimiento vigente en {linea}, verificando parámetros reales, estado de componentes y registros de turno."
            ),
            "quien_origino": f"Por determinar mediante inspección técnica y trazabilidad de operación/mantenimiento en {equipment} ({linea}).",
            "quien_detecto": f"Personal de operación o mantenimiento asignado a {linea} / {area} durante la marcha o inspección de {equipment}.",
            "a_quien_no_le_paso": (
                f"Otros equipos, líneas o puestos operativos que no comparten la condición específica o carga de {equipment} en {area}."
            ),
            "cuanto_perdida": (
                f"Evento de criticidad {criticality} en {equipment} ({linea}) por '{clean_desc}'; registrar horas de parada, "
                f"merma/reproceso de unidades y tiempo de atención."
            ),
            "frecuencia_y_extension": (
                f"Verificar si '{clean_desc}' es evento puntual o recurrente en {equipment} y evaluar extensión del desgaste o daño "
                f"en componentes asociados."
            ),
            "monto_impacto": (
                "Cuantificar el costo total sumando horas de paro/pérdida de producción, repuestos/insumos y horas-hombre de intervención."
            ),
            "cual_material": materiales,
            "marcas_formatos_producto": (
                f"Activo/Línea: {equipment} / {linea}. Registrar marca, modelo/serie del equipo, formato y producto/material en proceso."
            ),
            "donde_nacimiento": f"En el equipo/tag {equipment}, ubicado en {linea} ({area}).",
            "cuando_inicio": "Fecha, turno y hora en que se observó por primera vez la condición en el equipo (completar registro de bitácora).",
            "problema_enfocado": (
                f"En {equipment} ({linea}, área {area}), se presentó '{clean_desc}', afectando la operación normal del sistema y "
                f"requiriendo contención inmediata, diagnóstico técnico y cierre bajo formato MAF-F-054."
            ),
            "accion_inmediata": accion_inm,
            "modo_falla": f"{'Degradación / anomalía operativa en ' + equipment + ': ' + clean_desc if is_afa else clean_desc}.",
            "efecto": f"Riesgo de parada no programada, desviación de calidad/proceso o pérdida de confiabilidad en {linea} ({area}).",
            "consecuencia": (
                f"Impacto operativo y de seguridad/confiabilidad de criticidad {criticality} en {area}; exige verificación en campo "
                f"y plan de acciones con responsables y fechas."
            ),
            "porque1": p1,
            "porque2": p2,
            "porque3": p3,
            "porque4": p4,
            "porque5": p5,
            "causa_fisica": fisica,
            "causa_contribuyente": contribuyente,
            "causa_raiz": raiz,
            "acciones": [
                {
                    "accion": f"Ejecutar contención inmediata, inspección física/medición y verificación de seguridad en {equipment}",
                    "objetivo": "Contener el riesgo operativo y estabilizar el equipo en condición segura",
                    "responsable": "Supervisor de Operaciones / Técnico Mecánico",
                    "prioridad": criticality,
                    "fecha": "2026-12-15",
                    "estado": "Pendiente",
                    "tipo": "Inmediata",
                },
                {
                    "accion": f"Diagnosticar y corregir la condición técnica o componente afectado en {equipment} ({linea})",
                    "objetivo": "Restablecer la condición operativa y parámetros nominales del equipo",
                    "responsable": "Ing. de Mantenimiento",
                    "prioridad": criticality,
                    "fecha": "2026-12-20",
                    "estado": "Pendiente",
                    "tipo": "Correctiva",
                },
                {
                    "accion": f"Incorporar puntos de verificación/inspección preventiva y criterios de aceptación en {equipment}",
                    "objetivo": "Prevenir la recurrencia del evento en operaciones futuras",
                    "responsable": leader or "Especialista en Confiabilidad",
                    "prioridad": "Alta",
                    "fecha": "2027-01-05",
                    "estado": "Pendiente",
                    "tipo": "Preventiva",
                },
                {
                    "accion": f"Estandarizar rutina de control de condición y auditar eficacia del cierre en {area}",
                    "objetivo": "Eliminar la causa raíz sistémica y asegurar sostenibilidad",
                    "responsable": leader or "Especialista en Confiabilidad",
                    "prioridad": "Alta",
                    "fecha": "2027-01-20",
                    "estado": "Pendiente",
                    "tipo": "Causa Raíz",
                },
            ],
        }
