"""Descarga y audita las fuentes públicas de ICETEX en datos.gov.co.

Uso: python Scripts/01_download_sources.py
Requiere: requests y pandas.

Los CSV existentes se conservan: el proceso se detiene antes de sobrescribirlos.
La auditoría es descriptiva y no modifica, imputa ni cruza observaciones.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests

BASE_URL = "https://www.datos.gov.co"
DATASETS = {
    "creditos_otorgados": "26bn-e42j",
    "creditos_renovados": "nvcf-b8a3",
    "comportamiento_cartera": "dugh-vkir",
    "nuevos_beneficiarios": "f673-3gn8",
}
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data" / "Raw" / "ICETEX"
METADATA = RAW / "Metadata"
AUDIT = ROOT / "Documentacion" / "Auditoria_fuentes"
PAGE_SIZE = 50_000
TIMEOUT = 120

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "ColombiaEnDatos-ICETEX-Research/1.0"})


def get_json(url: str, params: dict[str, Any] | None = None) -> Any:
    response = SESSION.get(url, params=params, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def download_metadata(name: str, dataset_id: str) -> dict[str, Any]:
    metadata = get_json(f"{BASE_URL}/api/views/{dataset_id}.json")
    path = METADATA / f"{name}_metadata.json"
    path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata


def download_dataset(name: str, dataset_id: str) -> tuple[Path, int, int]:
    """Paginates in stable Socrata row order; writes only after all pages arrive."""
    output = RAW / f"{name}.csv"
    if output.exists():
        raise FileExistsError(f"Se protege el original existente: {output}")
    url = f"{BASE_URL}/resource/{dataset_id}.json"
    temporary = output.with_suffix(".csv.part")
    count = pages = 0
    columns: list[str] = []
    try:
        with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
            writer: csv.DictWriter | None = None
            offset = 0
            while True:
                batch = get_json(url, {"$limit": PAGE_SIZE, "$offset": offset, "$order": ":id"})
                if not isinstance(batch, list):
                    raise ValueError(f"Respuesta inesperada para {name}: se esperaba una lista JSON")
                if not batch:
                    break
                pages += 1
                # Keep the union of fields if the API omits a key in some records.
                for row in batch:
                    for key in row:
                        if key not in columns:
                            columns.append(key)
                if writer is None:
                    writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
                    writer.writeheader()
                elif len(columns) > len(writer.fieldnames or []):
                    # Socrata schemas should be stable; fail rather than silently lose a later field.
                    raise ValueError(f"Esquema cambió durante paginación de {name}; descarga temporal descartada")
                writer.writerows(batch)
                count += len(batch)
                offset += len(batch)
                print(f"  {name}: {count:,} registros (página {pages})")
                if len(batch) < PAGE_SIZE:
                    break
                time.sleep(0.1)
        if pages == 0:
            temporary.write_text("", encoding="utf-8-sig")
        temporary.replace(output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return output, count, pages


def classify(name: str) -> str:
    key = name.lower()
    if re.search(r"(fecha|periodo|vigencia|anio|año|mes|semestre|trimestre|corte)", key):
        return "temporal"
    if re.search(r"(valor|monto|saldo|capital|interes|interés|cartera|pesos|desembolso|cuota)", key):
        return "financiera (candidata por nombre)"
    if re.search(r"(depto|departamento|municip|ciudad|territor|codigo_dane|cod_dane|region|región)", key):
        return "territorial (candidata por nombre)"
    if re.search(r"(^id$|id_|_id$|codigo|código|numero|número|documento|credito|crédito|obligacion|obligación)", key):
        return "identificador o llave candidata (no validada)"
    return "otra / por revisar"


def period_summary(df: pd.DataFrame, columns: list[str]) -> str:
    candidates = [c for c in columns if classify(c) == "temporal"]
    details = []
    for col in candidates:
        values = df[col].dropna().astype(str)
        if values.empty:
            details.append(f"{col}: sin valores observados")
            continue
        # Preserve source strings; infer only a descriptive range when parseable.
        parsed = pd.to_datetime(values, errors="coerce", format="mixed")
        if parsed.notna().any():
            details.append(f"{col}: {parsed.min().date()} a {parsed.max().date()} ({parsed.nunique():,} valores distintos parseables)")
        else:
            details.append(f"{col}: {values.nunique():,} valores distintos; ejemplos {', '.join(values.drop_duplicates().head(5))}")
    return "; ".join(details) if details else "No identificada automáticamente; revisar diccionario y metadatos."


def audit_one(name: str, dataset_id: str, metadata: dict[str, Any], expected_rows: int) -> tuple[str, list[dict[str, Any]]]:
    path = RAW / f"{name}.csv"
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    view_cols = {c.get("fieldName"): c for c in metadata.get("columns", []) if isinstance(c, dict)}
    variables = []
    for col in df.columns:
        s = df[col]
        meta = view_cols.get(col, {})
        variables.append({
            "conjunto": name,
            "variable": col,
            "tipo_inferido_csv": str(s.dtype),
            "tipo_socrata": meta.get("dataTypeName", ""),
            "descripcion_metadatos": meta.get("description", ""),
            "faltantes_n": int(s.isna().sum()),
            "faltantes_pct": round(float(s.isna().mean() * 100), 4) if len(df) else 0,
            "valores_distintos": int(s.nunique(dropna=True)),
            "clasificacion_preliminar": classify(col),
        })
    duplicate_rows = int(df.duplicated().sum())
    key_candidates = [c for c in df.columns if "identificador" in classify(c)]
    candidate_uniqueness = "; ".join(f"{c}: {df[c].nunique(dropna=True):,}/{df[c].notna().sum():,} no nulos distintos" for c in key_candidates) or "Ninguna detectada por nombre"
    descriptions = [str(c.get("description", "")).strip() for c in metadata.get("columns", []) if isinstance(c, dict) and c.get("description")]
    unit = "No determinada con evidencia suficiente; no asumir persona."
    text = f"""# Auditoría exploratoria: {name}

- Fuente: [{BASE_URL}/d/{dataset_id}](https://www.datos.gov.co/d/{dataset_id}) (API Socrata)
- Filas en CSV: {len(df):,}; registros recibidos en paginación: {expected_rows:,}; coincidencia: **{len(df) == expected_rows}**.
- Columnas: {len(df.columns):,}.
- Duplicados de fila exacta: {duplicate_rows:,} (medidos sobre la representación cargada por pandas).
- Unidad de observación: {unit}
- Periodos disponibles (detección preliminar): {period_summary(df, list(df.columns))}
- Variables territoriales y financieras: revisar el diccionario; se marcan candidatas solo por nombre, sin asumir semántica.
- Posibles identificadores: {candidate_uniqueness}. Unicidad, estabilidad y significado no están validados.
- Limitaciones: la lectura CSV infiere tipos; valores de fecha/número pueden quedar como texto. Los duplicados exactos no equivalen a duplicados de entidad. La detección de periodo y clasificación semántica es heurística. Consultar metadatos oficiales y definiciones antes de cualquier análisis.

## Variables

| Variable | Tipo inferido | Tipo Socrata | Faltantes | Distintos | Clasificación preliminar |
|---|---|---|---:|---:|---|
"""
    for v in variables:
        text += f"| `{v['variable']}` | {v['tipo_inferido_csv']} | {v['tipo_socrata']} | {v['faltantes_n']:,} ({v['faltantes_pct']:.2f}%) | {v['valores_distintos']:,} | {v['clasificacion_preliminar']} |\n"
    text += "\n## Descripciones en metadatos\n\n"
    text += "\n".join(f"- {d}" for d in descriptions) if descriptions else "No hay descripciones de campos disponibles en los metadatos."
    text += "\n"
    return text, variables


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    METADATA.mkdir(parents=True, exist_ok=True)
    AUDIT.mkdir(parents=True, exist_ok=True)
    existing = [str(RAW / f"{n}.csv") for n in DATASETS if (RAW / f"{n}.csv").exists()]
    if existing:
        print("No se sobrescriben CSV existentes. Muévalos o respáldelos manualmente antes de una nueva extracción:\n" + "\n".join(existing), file=sys.stderr)
        return 2
    manifests = []
    all_variables = []
    errors = []
    for name, dataset_id in DATASETS.items():
        print(f"\nDescargando {name} ({dataset_id})")
        try:
            metadata = download_metadata(name, dataset_id)
            path, rows, pages = download_dataset(name, dataset_id)
            report, variables = audit_one(name, dataset_id, metadata, rows)
            (AUDIT / f"{name}_auditoria.md").write_text(report, encoding="utf-8")
            all_variables.extend(variables)
            manifests.append({"conjunto": name, "id": dataset_id, "archivo": str(path.relative_to(ROOT)), "filas_recibidas": rows, "paginas": pages, "columnas": len(variables), "metadatos": str((METADATA / f"{name}_metadata.json").relative_to(ROOT)), "auditoria": str((AUDIT / f"{name}_auditoria.md").relative_to(ROOT)), "estado": "ok"})
        except (requests.RequestException, ValueError, OSError, pd.errors.ParserError) as exc:
            errors.append({"conjunto": name, "id": dataset_id, "error": str(exc)})
            print(f"Error en {name}: {exc}", file=sys.stderr)
    pd.DataFrame(all_variables).to_csv(AUDIT / "diccionario_preliminar_variables.csv", index=False, encoding="utf-8-sig")
    manifest = {"generado_utc": datetime.now(timezone.utc).isoformat(), "base_url": BASE_URL, "metodo": "Socrata API JSON paginada con $order=:id", "page_size": PAGE_SIZE, "resultados": manifests, "errores": errors, "completo": len(manifests) == len(DATASETS) and not errors}
    (AUDIT / "manifiesto_descarga.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = ["# Auditoría de fuentes ICETEX", "", f"Extracción UTC: {manifest['generado_utc']}", "", "| Conjunto | ID | Filas | Columnas | Páginas | Estado |", "|---|---|---:|---:|---:|---|"]
    summary.extend(f"| {m['conjunto']} | {m['id']} | {m['filas_recibidas']:,} | {m['columnas']} | {m['paginas']} | {m['estado']} |" for m in manifests)
    if errors:
        summary += ["", "## Errores", ""] + [f"- {e['conjunto']}: {e['error']}" for e in errors]
    summary += ["", "## Criterio de integridad", "", "Cada página se solicita en orden `:id`; el conteo escrito se compara con el total recibido. El manifiesto registra errores y completitud. Esta verificación detecta interrupciones de páginas, pero no demuestra que la publicación de origen sea completa ni que no cambie mientras se descarga.", ""]
    (AUDIT / "README.md").write_text("\n".join(summary), encoding="utf-8")
    print("\nProceso finalizado." if manifest["completo"] else "\nProceso finalizado con errores; revisar manifiesto.")
    return 0 if manifest["completo"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
