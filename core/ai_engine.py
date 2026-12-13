import os
import json
import re
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class AIEngine:
    """Motor unificado de Inteligencia Artificial Industrial para ACR y AFA."""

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
        match = re.search(rf"-\s*{re.escape(label)}:\s*(.+)", prompt)
        return match.group(1).strip() if match else default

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
                    "content": "Eres un experto senior en ingeniería de confiabilidad, ACR y AFA bajo formato MAF-F-054 / MAN-F-054. Responde estrictamente en JSON válido analizando solo el caso indicado.",
                },
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        return json.loads(content)

    def _fallback_response(self, prompt: str) -> Dict[str, Any]:
        title = self._extract_field(prompt, "Título del Evento", "") or self._extract_field(
            prompt, "Título del AFA", "Evento Operativo"
        )
        area = self._extract_field(prompt, "Área / Planta", "") or self._extract_field(
            prompt, "Área / Sistema", "Mantenimiento / Operaciones"
        )
        linea = self._extract_field(prompt, "Línea / Sistema", "") or self._extract_field(
            prompt, "Línea / Proceso", "Línea de Producción"
        )
        equipment = self._extract_field(prompt, "Equipo / Tag / Activo", "") or self._extract_field(
            prompt, "Equipo / Componente / Tag", "Equipo en evaluación"
        )
        criticality = self._extract_field(prompt, "Criticidad", "Alta")
        leader = self._extract_field(prompt, "Líder del Análisis", "") or self._extract_field(
            prompt, "Líder del AFA", "Ing. Confiabilidad"
        )
        participants = self._extract_field(
            prompt, "Participantes", "Ing. Confiabilidad, Mantenimiento, Operaciones, Seguridad"
        )
        desc = self._extract_field(prompt, "Descripción del Problema Inicial (tal como se reportó)", "") or self._extract_field(
            prompt, "Descripción del Modo de Falla y Síntomas Observados", "Falla reportada en operación."
        )

        clean_desc = desc.strip().rstrip(".")
        return {
            "participantes": f"Líder: {leader} | Equipo: {participants}",
            "problema_inicial": f"Reporte inicial en {area} ({linea}, {equipment}): {clean_desc}.",
            "que_paso": f"Se observó el evento '{title}' en {equipment} ({linea}): {clean_desc}.",
            "tarea_que_fallo": f"Ejecución nominal de la operación/función en {equipment} dentro de {area}.",
            "que_debio_pasar": f"El equipo {equipment} debía operar dentro de sus parámetros nominales y criterios de aceptación sin presentar '{clean_desc}'.",
            "como_ocurrio": f"Durante la operación en {linea}, se presentó la desviación '{clean_desc}', afectando la continuidad o integridad funcional del sistema.",
            "alcance_y_flujos": f"Alcance delimitado a {area} / {linea} / {equipment}. Revisar flujo de materiales, señales/información de control y secuencia operativa asociada (anexar fotos, gráficos o bosquejos de campo).",
            "ejecucion_trabajo": f"Trabajo ejecutado bajo condiciones operativas de {linea}; verificar desviaciones frente al procedimiento estándar y registros de campo.",
            "quien_origino": f"Condición operativa/técnica asociada al proceso o mantenimiento en {equipment} (por validar con evidencia de campo).",
            "quien_detecto": f"Personal operativo / mantenimiento en {area} durante la ejecución o inspección en {equipment}.",
            "a_quien_no_le_paso": f"Equipos, líneas o puestos paralelos que no comparten la condición específica en {equipment} ({linea}).",
            "cuanto_perdida": f"Impacto asociado a '{clean_desc}' en {equipment} (criticidad {criticality}); cuantificar horas de parada, unidades afectadas y tiempos de respuesta.",
            "frecuencia_y_extension": f"Evaluar recurrencia histórica del síntoma '{clean_desc}' y extensión del daño en {equipment} y componentes adyacentes.",
            "monto_impacto": "Por cuantificar con costos de intervención, repuestos, mano de obra y pérdida de producción/OEE.",
            "cual_material": f"Componentes, insumos o materiales vinculados a {equipment} en {linea}.",
            "marcas_formatos_producto": f"Línea/Activo: {linea} - {equipment} (completar marcas, códigos, formatos o producto intermedio/terminado específico del lote).",
            "donde_nacimiento": f"Punto de origen en {equipment} ({linea}, área {area}).",
            "cuando_inicio": "Desde el momento en que se manifestó por primera vez la condición en la operación (completar fecha/hora/turno exacto).",
            "problema_enfocado": f"En {equipment} ({linea}, área {area}), se presentó '{clean_desc}', requiriendo contención inmediata y análisis de causa raíz bajo formato MAF-F-054.",
            "accion_inmediata": f"Aislar/asegurar {equipment}, aplicar contención inmediata sobre '{clean_desc}' y registrar estado de seguridad.",
            "modo_falla": f"Falla funcional/operativa en {equipment}: {clean_desc}.",
            "efecto": f"Interrupción o degradación del desempeño en {linea} ({area}).",
            "consecuencia": f"Riesgo operativo y de confiabilidad de criticidad {criticality}; requiere cierre de acciones verificables.",
            "porque1": f"Porque se materializó '{clean_desc}' en {equipment} durante la operación.",
            "porque2": f"Porque existió una condición técnica, de ajuste, desgaste, parámetro o ejecución que permitió '{clean_desc}'.",
            "porque3": "Porque los controles preventivos/detectivos vigentes no detectaron o contuvieron la desviación a tiempo.",
            "porque4": "Porque los estándares operativos, pautas de mantenimiento o criterios de verificación no cubrían completamente el escenario.",
            "porque5": f"Porque el sistema de gestión de confiabilidad y control de procesos en {area} requiere fortalecer la estandarización, inspección y trazabilidad.",
            "causa_fisica": f"Manifestación física observada en {equipment}: {clean_desc}.",
            "causa_contribuyente": "Condiciones operativas, de entorno o de ejecución del trabajo asociadas al evento.",
            "causa_raiz": f"Deficiencia sistémica en estándares de control, mantenimiento o verificación preventiva aplicada a {equipment}.",
            "acciones": [
                {
                    "accion": f"Ejecutar contención inmediata y verificación de seguridad en {equipment}",
                    "objetivo": "Contener el evento y estabilizar la condición operativa",
                    "responsable": "Supervisor de Operaciones / Mantenimiento",
                    "prioridad": criticality if criticality in ["Alta", "Media", "Baja"] else "Alta",
                    "fecha": "2026-12-20",
                    "estado": "Pendiente",
                    "tipo": "Inmediata",
                },
                {
                    "accion": f"Corregir la condición física/técnica identificada en {equipment}",
                    "objetivo": "Restablecer la condición operativa estándar",
                    "responsable": "Mantenimiento / Ingeniería",
                    "prioridad": criticality if criticality in ["Alta", "Media", "Baja"] else "Alta",
                    "fecha": "2026-12-27",
                    "estado": "Pendiente",
                    "tipo": "Correctiva",
                },
                {
                    "accion": "Actualizar pauta preventiva, inspección o procedimiento operativo del puesto",
                    "objetivo": "Prevenir repetición del problema en condiciones similares",
                    "responsable": "Ingeniería de Confiabilidad",
                    "prioridad": "Alta",
                    "fecha": "2027-01-10",
                    "estado": "Pendiente",
                    "tipo": "Preventiva",
                },
                {
                    "accion": "Implementar control sistémico / verificación periódica y auditar eficacia",
                    "objetivo": "Eliminar la causa raíz sistémica del evento",
                    "responsable": leader or "Ing. Confiabilidad",
                    "prioridad": "Alta",
                    "fecha": "2027-01-24",
                    "estado": "Pendiente",
                    "tipo": "Causa Raíz",
                },
            ],
        }
