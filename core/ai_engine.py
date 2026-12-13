import os
import json
import re
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class AIEngine:
    """Motor unificado de Inteligencia Artificial Industrial para ACR y AFA bajo formato MAN-F-054."""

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

    def _summarize_text(self, text: str, max_len: int = 180) -> str:
        cleaned = re.sub(r"^(Por medio del presente informo que\s+)", "", text.strip(), flags=re.IGNORECASE)
        cleaned = re.sub(r"\s+", " ", cleaned).strip().rstrip(".")
        if len(cleaned) <= max_len:
            return cleaned
        short = cleaned[:max_len].rsplit(" ", 1)[0].strip()
        return short or cleaned[:max_len].strip()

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
                        "Eres un ingeniero senior en confiabilidad industrial y mantenimiento bajo formato MAN-F-054. "
                        "Redacta respuestas técnicas breves, claras y específicas para cada campo sin repetir texto."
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
            prompt, "Título del AFA", "Anomalía en Equipo Industrial"
        )
        area = self._extract_field(prompt, "Área", "") or self._extract_field(
            prompt, "Área / Sistema", "Mantenimiento"
        )
        linea = self._extract_field(prompt, "Línea / Planta", "") or self._extract_field(
            prompt, "Línea / Proceso", "Línea Operativa"
        )
        equipment = self._extract_field(prompt, "Equipo / Tag", "") or self._extract_field(
            prompt, "Equipo / Componente / Tag", "Equipo"
        )
        criticality = self._extract_field(prompt, "Criticidad", "Alta")
        if criticality not in ("Alta", "Media", "Baja"):
            criticality = "Alta"
        leader = self._extract_field(prompt, "Líder de Análisis", "") or self._extract_field(
            prompt, "Líder del AFA", "Especialista en Confiabilidad"
        )
        participants = self._extract_field(
            prompt, "Participantes", "Ing. de Mantenimiento, Supervisor de Operaciones, Técnico Mecánico"
        )
        raw_desc = (
            self._extract_field(prompt, "Descripción del Problema Inicial", "")
            or self._extract_field(prompt, "Descripción del Modo de Falla y Síntomas Observados", "")
            or title
        )
        evidencias_raw = self._extract_block(
            prompt, "EVIDENCIAS Y DOCUMENTOS ADJUNTOS:", "RESPONDE EXCLUSIVAMENTE"
        )

        short_title = self._summarize_text(title, 90)
        short_desc = self._summarize_text(raw_desc, 220)
        combined = f"{title.lower()} {raw_desc.lower()} {evidencias_raw.lower()}"

        averia_match = re.search(r"Aver[íi]a\s*N[°o]?\s*\d+", raw_desc, re.IGNORECASE)
        averia_ref = f" ({averia_match.group(0)})" if averia_match else ""

        has_filter_issue = any(k in combined for k in ["filtro", "tambor", "saturación", "saturacion", "limpieza"])
        has_thermal_trip = any(k in combined for k in ["térmico", "termico", "protección térmica", "proteccion termica", "disparo"])
        has_extraction_issue = any(k in combined for k in ["extracción", "extraccion", "polvo", "powder", "succión", "succion", "vacío", "vacio", "bomba"])

        if has_extraction_issue or has_filter_issue or has_thermal_trip:
            enfocado = (
                f"En {equipment} ({linea}), se reportó {short_title.lower()}{averia_ref} con disparo térmico en prueba "
                f"y saturación del tambor portafiltro y elemento filtrante."
            )
            que_paso = (
                f"Ruido anormal en extracción de polvos en {equipment}, inspección de fajas y mangueras corrugadas, "
                f"y disparo del térmico durante prueba operativa."
            )
            tarea_fallo = f"Extracción continua y estable de polvos en {equipment} sin sobrecarga térmica ni ruido anómalo."
            debio_pasar = f"Operación estable del sistema de extracción en {equipment} con flujo nominal y sin disparo térmico."
            como_ocurrio = (
                f"La saturación del filtro incrementó la resistencia al flujo/sobrecarga en prueba, provocando disparo térmico "
                f"y persistencia parcial del ruido en {equipment}."
            )
            alcance = f"Sistema de extracción de polvos, fajas, mangueras corrugadas y conjunto filtrante del equipo {equipment} en {linea}."
            ejecucion = "Inspección visual de fajas y mangueras seguida de prueba de marcha donde actuó la protección térmica."
            quien_origino = "Condición de saturación filtrante y carga del sistema de extracción en el equipo."
            quien_detecto = "Operador y técnicos de mantenimiento de turno durante la operación y prueba."
            a_quien_no = "Estaciones o líneas paralelas sin saturación filtrante ni restricción en extracción."
            cuanto_perdida = f"Parada del equipo {equipment} en prueba operativa y entrega a mantenimiento para limpieza y diagnóstico{averia_ref}."
            frecuencia_ext = "Evento registrado en bitácora/averia; ruido residual menor tras prueba con filtro saturado."
            monto_impacto = "Por consolidar: tiempo de detención de línea, limpieza/repuestos de filtro y horas de mantenimiento."
            materiales = "Tambor portafiltro, elemento filtrante, fajas de transmisión y mangueras corrugadas de extracción."
            marcas_prod = f"Equipo {equipment} / Línea {linea} (validar código de filtro y referencia en plano/manual adjunto)."
            donde_nace = f"Sistema de extracción de polvos y conjunto filtrante del equipo {equipment} ({linea})."
            cuando_inicio = "Durante operación en turno previo a la prueba funcional y entrega a mantenimiento."
            accion_inm = f"Mantener equipo {equipment} bloqueado/entregado a mantenimiento, limpiar tambor y elemento filtrante y verificar estado térmico."
            p1 = f"Porque se activó la protección térmica y persistió ruido anómalo en la extracción de {equipment}."
            p2 = "Porque el tambor portafiltro y el elemento filtrante presentaron saturación y restricción al flujo."
            p3 = "Porque la acumulación de polvo no fue limpiada ni detectada antes de la prueba operativa."
            p4 = "Porque la frecuencia actual de limpieza o cambio del elemento filtrante es insuficiente para la carga de polvo."
            p5 = f"Porque el plan preventivo de {area} para {equipment} no contempla control de presión diferencial/saturación ni frecuencia ajustada."
            fisica = "Saturación del tambor portafiltro y elemento filtrante con restricción del flujo y sobrecarga térmica en prueba."
            contribuyente = "Frecuencia de limpieza/cambio de elemento filtrante no ajustada a la generación real de polvo en la línea."
            raiz = f"Falta de criterios de control de saturación filtrante y frecuencia preventiva periódica en el plan de mantenimiento de {equipment}."
            acc_1 = f"Ejecutar limpieza del tambor portafiltro y elemento filtrante en {equipment} y verificar rearme seguro del térmico"
            acc_2 = f"Evaluar fajas, mangueras corrugadas, bomba/motor y parámetros eléctricos tras limpieza en {equipment}"
            acc_3 = f"Reevaluar y ajustar la frecuencia de limpieza y cambio del elemento filtrante en {equipment} ({linea})"
            acc_4 = f"Incorporar inspección periódica de saturación filtrante y corriente/temperatura en pauta preventiva de {equipment}"
        else:
            enfocado = f"En {equipment} ({linea}), se presentó {short_title.lower()}{averia_ref}: {short_desc}."
            que_paso = f"{short_title} en {equipment} ({linea}) durante la operación."
            tarea_fallo = f"Funcionamiento nominal y continuo del equipo {equipment} en {linea}."
            debio_pasar = f"Operación estable del equipo {equipment} dentro de parámetros normales sin {short_title.lower()}."
            como_ocurrio = f"Se evidenció {short_desc} durante la operación en {linea}, requiriendo intervención técnica."
            alcance = f"Equipo {equipment} y subsistemas asociados en {linea} ({area})."
            ejecucion = "Evaluación en campo frente a condiciones operativas y pauta de mantenimiento vigente."
            quien_origino = "Condición técnica/operativa del equipo o proceso a confirmar en inspección."
            quien_detecto = "Personal de operación o mantenimiento de turno en el área."
            a_quien_no = "Equipos o líneas que operan dentro de parámetros normales sin la condición."
            cuanto_perdida = f"Afectación operativa de criticidad {criticality} en {equipment} ({linea}){averia_ref}."
            frecuencia_ext = "Evaluar recurrencia y alcance físico del daño en componentes asociados."
            monto_impacto = "Por cuantificar según tiempo de parada, repuestos y horas-hombre."
            materiales = f"Componentes y consumibles asociados al equipo {equipment}."
            marcas_prod = f"Equipo {equipment} / Línea {linea}."
            donde_nace = f"Equipo {equipment}, línea {linea} ({area})."
            cuando_inicio = "Al manifestarse la condición durante la operación del turno."
            accion_inm = f"Asegurar condición segura en {equipment} y aplicar contención inmediata sobre el evento."
            p1 = f"Porque se presentó {short_title.lower()} en {equipment} durante la operación."
            p2 = "Porque existió una desviación física, mecánica, eléctrica o de proceso en el equipo."
            p3 = "Porque los controles preventivos o de inspección vigentes no contuvieron la desviación a tiempo."
            p4 = "Porque los procedimientos o pautas preventivas requieren criterios de control más precisos."
            p5 = f"Porque la gestión preventiva del área {area} requiere estandarizar controles y verificación de eficacia."
            fisica = f"Desviación o degradación física identificada en {equipment}: {short_desc}."
            contribuyente = "Condiciones operativas o de mantenimiento del equipo por verificar en campo."
            raiz = f"Estándares de control preventivo y verificación periódica insuficientes para {equipment} en {area}."
            acc_1 = f"Ejecutar contención inmediata y verificación de seguridad en {equipment}"
            acc_2 = f"Corregir la condición técnica o componente afectado en {equipment}"
            acc_3 = f"Actualizar pauta de inspección preventiva y criterios de aceptación en {equipment}"
            acc_4 = f"Auditar cierre y eficacia de controles preventivos en {area}"

        result = {
            "participantes": participants,
            "problema_inicial": f"{short_title} en {equipment} ({linea}): {short_desc}.",
            "que_paso": que_paso,
            "tarea_que_fallo": tarea_fallo,
            "que_debio_pasar": debio_pasar,
            "como_ocurrio": como_ocurrio,
            "alcance_y_flujos": alcance,
            "ejecucion_trabajo": ejecucion,
            "quien_origino": quien_origino,
            "quien_detecto": quien_detecto,
            "a_quien_no_le_paso": a_quien_no,
            "cuanto_perdida": cuanto_perdida,
            "frecuencia_y_extension": frecuencia_ext,
            "monto_impacto": monto_impacto,
            "cual_material": materiales,
            "marcas_formatos_producto": marcas_prod,
            "donde_nacimiento": donde_nace,
            "cuando_inicio": cuando_inicio,
            "problema_enfocado": enfocado,
            "accion_inmediata": accion_inm,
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
                    "accion": acc_1,
                    "objetivo": "Contener el riesgo y estabilizar el equipo de forma segura",
                    "responsable": "Supervisor de Operaciones",
                    "prioridad": criticality,
                    "fecha": "2026-12-15",
                    "estado": "Pendiente",
                    "tipo": "Inmediata",
                },
                {
                    "accion": acc_2,
                    "objetivo": "Restablecer la condición operativa y parámetros del equipo",
                    "responsable": "Ing. de Mantenimiento",
                    "prioridad": criticality,
                    "fecha": "2026-12-20",
                    "estado": "Pendiente",
                    "tipo": "Correctiva",
                },
                {
                    "accion": acc_3,
                    "objetivo": "Prevenir recurrencia ajustando frecuencia y criterios de control",
                    "responsable": leader or "Especialista en Confiabilidad",
                    "prioridad": "Alta",
                    "fecha": "2027-01-05",
                    "estado": "Pendiente",
                    "tipo": "Preventiva",
                },
                {
                    "accion": acc_4,
                    "objetivo": "Asegurar sostenibilidad y cierre efectivo de la causa raíz",
                    "responsable": "Jefatura de Mantenimiento",
                    "prioridad": "Alta",
                    "fecha": "2027-01-20",
                    "estado": "Pendiente",
                    "tipo": "Causa Raíz",
                },
            ],
        }
        if is_afa:
            result["modo_falla"] = f"{short_title} por saturación filtrante / sobrecarga en {equipment}."
            result["efecto"] = f"Detención por protección térmica y ruido anómalo en {equipment} ({linea})."
            result["consecuencia"] = f"Riesgo de indisponibilidad del equipo y parada de proceso de criticidad {criticality}."
        return result
