#!/usr/bin/env python3
"""Crea docs/ en un proyecto a partir de las plantillas del flujo.

Uso: python init_proyecto.py <ruta-del-proyecto> --nivel mini|estandar|completo
                             [--nombre NOMBRE] [--agents-md] [--dry-run]

No sobrescribe archivos existentes; informa cuáles omitió. Los mensajes de
consola son ASCII para no romperse en consolas Windows con cp1252/cp437.
"""
from __future__ import annotations

import argparse
import datetime
import shutil
import sys
from pathlib import Path

PLANTILLAS = Path(__file__).resolve().parent.parent / "assets" / "plantillas"

MINI = ["PROYECTO.md", "ESTADO.md"]
ESTANDAR = [
    "00-idea.md", "01-requisitos.md", "02-riesgos.md", "03-plan-tecnico.md",
    "04-arquitectura.md", "05-plan-entrega.md", "06-construccion.md",
    "07-verificacion.md", "08-despliegue.md", "09-operacion.md",
    "10-mantenimiento.md", "ESTADO.md",
]
COMPLETO = ESTANDAR + ["matriz-amenazas.md", "runbook.md", "metricas-dora.md"]
NIVELES = {"mini": MINI, "estandar": ESTANDAR, "completo": COMPLETO}

AGENTS_INICIO = "<!-- flujo-proyecto:inicio -->"
AGENTS_FIN = "<!-- flujo-proyecto:fin -->"
AGENTS_BLOQUE = f"""{AGENTS_INICIO}
## Flujo de proyecto (`flujo-proyecto`)

Este proyecto se gobierna con el flujo `flujo-proyecto` (11 fases, 0-10) y su estado vive en `docs/ESTADO.md`.

- Antes de trabajar: lee `docs/ESTADO.md` (fase actual, puertas, decisiones, siguiente paso).
- No escribas código de producto antes de la puerta 5; los spikes de la fase 2 son la excepción y se marcan descartables.
- No cierres una fase sin evidencia escrita en su entregable; la verificación va en `docs/07-verificacion.md`.
- Si el proyecto ya tiene `docs/`, no lo rehagas: continúa desde `ESTADO.md` y actualízalo al terminar cada fase, cambiando solo tu sección.
- Toda decisión difícil de revertir se registra como ADR en `docs/adr/`.
{AGENTS_FIN}"""


def _utf8_salida() -> None:
    """Evita UnicodeEncodeError al imprimir en consolas Windows heredadas."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError, OSError):
            pass


def _plantilla(nombre: str) -> str:
    ruta = PLANTILLAS / nombre
    if not ruta.is_file():
        raise SystemExit(f"ERROR: falta la plantilla {ruta}")
    return ruta.read_text(encoding="utf-8")


def _escribir(destino: Path, texto: str) -> None:
    """Escribe UTF-8 con salto de línea LF en cualquier plataforma (compatible con 3.8)."""
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def _render(nombre: str, texto: str, proyecto: str, nivel: str, hoy: str) -> str:
    if nombre == "ESTADO.md":
        return (texto.replace("<nombre>", proyecto)
                     .replace("<mini | estandar | completo>", nivel)
                     .replace("<0–10 y nombre>", "0 · Concepción")
                     .replace("<fecha>", hoy, 1))
    if nombre == "PROYECTO.md":
        return texto.replace("<Nombre del proyecto>", proyecto)
    return texto


def _agents_md_texto(actual: str | None, proyecto: str) -> tuple[str, str]:
    """Devuelve (texto final, estado): creado | actualizado | sin cambios."""
    if actual is None:
        cabecera = f"# {proyecto}\n\nInstrucciones para los agentes que trabajen en este repositorio.\n\n"
        return cabecera + AGENTS_BLOQUE + "\n", "creado"
    inicio, fin = actual.find(AGENTS_INICIO), actual.find(AGENTS_FIN)
    if inicio != -1 and fin > inicio:
        nuevo = actual[:inicio] + AGENTS_BLOQUE + actual[fin + len(AGENTS_FIN):]
        return nuevo, ("sin cambios" if nuevo == actual else "actualizado")
    separador = "" if actual.endswith("\n\n") else ("\n" if actual.endswith("\n") else "\n\n")
    return actual + separador + AGENTS_BLOQUE + "\n", "actualizado"


def main() -> int:
    _utf8_salida()
    ap = argparse.ArgumentParser(description="Crea docs/ con las plantillas del flujo de proyecto.")
    ap.add_argument("ruta", help="carpeta raíz del proyecto")
    ap.add_argument("--nivel", choices=sorted(NIVELES), default="estandar")
    ap.add_argument("--nombre", default=None, help="nombre del proyecto")
    ap.add_argument("--agents-md", action="store_true",
                    help="crea o completa AGENTS.md con el bloque del flujo")
    ap.add_argument("--dry-run", action="store_true", help="muestra qué haría sin escribir nada")
    a = ap.parse_args()

    if not PLANTILLAS.is_dir():
        print(f"ERROR: no encuentro las plantillas en {PLANTILLAS}", file=sys.stderr)
        return 1

    raiz = Path(a.ruta).expanduser().resolve()
    docs = raiz / "docs"
    proyecto = a.nombre or raiz.name
    hoy = datetime.date.today().isoformat()

    creados: list[str] = []
    omitidos: list[str] = []
    for f in NIVELES[a.nivel]:
        destino = docs / f
        if destino.exists():
            omitidos.append(f)
            continue
        texto = _render(f, _plantilla(f), proyecto, a.nivel, hoy)
        if not a.dry_run:
            docs.mkdir(parents=True, exist_ok=True)
            _escribir(destino, texto)
        creados.append(f)

    if a.nivel != "mini":
        destino = docs / "adr" / "0000-plantilla.md"
        if destino.exists():
            omitidos.append("adr/0000-plantilla.md")
        else:
            if not a.dry_run:
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(PLANTILLAS / "adr.md", destino)
            creados.append("adr/0000-plantilla.md")

    estado_agents = "no solicitado"
    if a.agents_md:
        ruta_agents = raiz / "AGENTS.md"
        actual = ruta_agents.read_text(encoding="utf-8") if ruta_agents.is_file() else None
        texto, estado_agents = _agents_md_texto(actual, proyecto)
        if estado_agents != "sin cambios" and not a.dry_run:
            _escribir(ruta_agents, texto)

    prefijo = "[dry-run] " if a.dry_run else ""
    print(f"{prefijo}Proyecto: {proyecto} | nivel: {a.nivel} | carpeta: {docs}")
    print(f"{prefijo}Creados: {', '.join(creados) or '(ninguno)'}")
    if omitidos:
        print(f"{prefijo}Omitidos (ya existian): {', '.join(omitidos)}")
    if a.agents_md:
        print(f"{prefijo}AGENTS.md: {estado_agents}")
    siguiente = "PROYECTO.md" if a.nivel == "mini" else "00-idea.md"
    print(f"{prefijo}Siguiente paso: fase 0 -> completar docs/{siguiente}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
