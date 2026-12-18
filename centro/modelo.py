"""Adaptador opcional de clasificación local. No ofrece herramientas ni acepta texto libre."""
from http.client import HTTPConnection, HTTPException
from time import monotonic

from cyber.base import exigir, hash_obj, serial
from .config import leer_json

INSTRUCCION = ("Clasifica solo el estado de esta tarea de práctica. "
               "Para cumple elige registrar. Para desviacion elige escalar. "
               "Para sin_datos elige abstenerse. Devuelve solamente el objeto JSON solicitado.")
DECISIONES = ["registrar", "escalar", "abstenerse"]


class Local:
    def __init__(self, cfg):
        self.cfg = cfg
        self.traza = []
        self.fin = monotonic() + cfg.timeout_segundos
        self.digest = None

    def consultar(self, ruta, obj=None):
        restante = self.fin - monotonic()
        exigir(restante > 0, "Presupuesto de tiempo agotado.")
        conexion = HTTPConnection("127.0.0.1", self.cfg.puerto_local, timeout=restante)
        try:
            conexion.request("POST" if obj else "GET", ruta, serial(obj).encode() if obj else None,
                             {"Content-Type": "application/json"})
            respuesta = conexion.getresponse()
            exigir(respuesta.status == 200, "Modelo local no disponible.")
            valor = leer_json(respuesta, self.cfg.max_bytes)
            exigir(isinstance(valor, dict) and monotonic() <= self.fin, "Respuesta local inválida.")
            return valor
        except (HTTPException, OSError) as exc:
            raise ValueError("No respondió el modelo local.") from exc
        finally:
            conexion.close()

    def __call__(self, solicitud):
        import json
        from .config import unicos
        exigir(len(self.traza) < self.cfg.max_consultas, "Presupuesto de consultas agotado.")
        dato = dict(modelo=self.cfg.modelo, prompt=hash_obj(INSTRUCCION),
                    solicitud=hash_obj(solicitud), resultado="abstencion")
        self.traza.append(dato)
        if self.digest is None:
            disponibles = self.consultar("/api/tags").get("models", [])
            self.digest = next((m.get("digest") for m in disponibles
                                if m.get("name") == self.cfg.modelo and not m.get("remote_host")), None)
        exigir(isinstance(self.digest, str) and len(self.digest) == 64, "Falta modelo local instalado.")
        dato["digest"] = self.digest
        schema = {"type": "object", "additionalProperties": False, "required": ["id", "decision"],
                  "properties": {"id": {"type": "string", "enum": [solicitud["id"]]},
                                 "decision": {"type": "string", "enum": DECISIONES}}}
        respuesta = self.consultar("/api/generate", dict(model=self.cfg.modelo, system=INSTRUCCION,
            prompt=serial(solicitud), stream=False, think=False, format=schema,
            options=dict(num_predict=64, num_ctx=2048, temperature=0)))
        exigir(respuesta.get("done") is True and respuesta.get("model") == self.cfg.modelo
               and isinstance(respuesta.get("response"), str), "Respuesta incompleta.")
        valor = json.loads(respuesta["response"], object_pairs_hook=unicos)
        exigir(isinstance(valor, dict) and set(valor) == {"id","decision"} and
               valor["id"] == solicitud["id"] and valor["decision"] in DECISIONES, "Dictamen inválido.")
        dato["resultado"] = valor["decision"]
        return valor
