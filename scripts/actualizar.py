#!/usr/bin/env python3
"""Descarga los resultados del Sorteo de Navidad y los guarda en data/resultados.json.

Lo ejecuta GitHub Actions cada 5 minutos el día del sorteo. Prueba, por orden:
  1. SELAE (Loterías y Apuestas del Estado): servicios JSON oficiales.
  2. RTVE: resumen de premios mayores y las 20 páginas de números premiados.
  3. El País: premios mayores.
Guarda la fuente con más números premiados. Importes en euros por décimo de 20 €.
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

YEAR = 2026
FECHA = "20261222"
SALIDA = Path(__file__).resolve().parent.parent / "data" / "resultados.json"
UA = {"User-Agent": "Mozilla/5.0 (porra-loteria-navidad; GitHub Actions)", "Accept-Language": "es-ES,es;q=0.9"}
CLAVES = ["primero", "segundo", "tercero"]


def get(url, timeout=30):
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r


def pad(n):
    d = re.sub(r"\D", "", str(n))
    return d[-5:].zfill(5) if d else None


def vacio():
    return {"primero": None, "segundo": None, "tercero": None, "cuartos": [], "quintos": []}


def selae():
    base = "https://www.loteriasyapuestas.es/servicios"
    h = {**UA, "Referer": "https://www.loteriasyapuestas.es/es/resultados/loteria-nacional/comprobar"}
    info = None
    for c in ("true", "false"):
        try:
            r = requests.get(f"{base}/buscadorSorteos?game_id=LNAC&celebrados={c}&fechaInicioInclusiva={FECHA}&fechaFinInclusiva={FECHA}", headers=h, timeout=30)
            r.raise_for_status()
            arr = r.json()
            arr = arr if isinstance(arr, list) else [arr]
            info = next((x for x in arr if "NAVIDAD" in str(x.get("nombre", "")).upper()), None)
            if info:
                break
        except Exception as e:  # noqa: BLE001
            print("SELAE buscador:", e)
    if not info:
        raise RuntimeError("SELAE sin datos")
    dec = lambda o: pad(o.get("decimo") if isinstance(o, dict) else o) if o else None  # noqa: E731
    lst = lambda x: [d for d in (dec(o) for o in (x or [])) if d]  # noqa: E731
    terceros = info.get("tercerosPremios")
    mayores = {
        "primero": dec(info.get("primerPremio")), "segundo": dec(info.get("segundoPremio")),
        "tercero": dec(terceros[0] if isinstance(terceros, list) and terceros else info.get("tercerPremio")),
        "cuartos": lst(info.get("cuartosPremios")), "quintos": lst(info.get("quintosPremios")),
    }
    premios = {}
    r = requests.get(f"{base}/premioDecimoWeb?idsorteo={info.get('id_sorteo')}", headers=h, timeout=60)
    r.raise_for_status()
    j = r.json()
    if isinstance(j, dict) and isinstance(j.get("compruebe"), list):
        cent = float(j.get("importePorDefecto") or 2000)
        for e in j["compruebe"]:
            n = pad(e.get("decimo"))
            if n:
                premios[n] = max(premios.get(n, 0), round(float(e.get("prize", 0)) / cent * 20, 2))
    return {"fuente": "SELAE (oficial)", "mayores": mayores, "premios": premios}


def rtve():
    root = "https://www.rtve.es/loterias/loteria-navidad/"
    soup = BeautifulSoup(get(root).text, "html.parser")
    ol = soup.find("ol", id=f"viewLoteria{YEAR}")
    if ol is None:
        raise RuntimeError(f"RTVE todavía no tiene el sorteo {YEAR}")
    mayores = vacio()
    for cls, key in (("p1", "primero"), ("p2", "segundo"), ("p3", "tercero"), ("p4", "cuartos"), ("p5", "quintos")):
        li = ol.find("li", class_=cls)
        vals = [pad(s.get_text(strip=True)) for s in li.find_all("span")] if li else []
        vals = [v for v in vals if v]
        if key in CLAVES:
            mayores[key] = vals[0] if vals else None
        else:
            mayores[key] = vals

    def pagina(start):
        s = BeautifulSoup(get(f"{root}Loteria_{start:05d}.shtml", 45).text, "html.parser")
        t = s.find("table", id="millares")
        out = {}
        if t is None:
            return out
        for tr in t.find_all("tr"):
            nn, pp = tr.select_one(".n"), tr.select_one(".p")
            tds = tr.find_all("td", recursive=False)
            if nn is not None and pp is not None:
                num, imp = nn.get_text(strip=True), pp.get_text(strip=True)
            elif len(tds) == 3:
                num, imp = tds[0].get_text(strip=True), tds[2].get_text(strip=True)
            else:
                continue
            num = num.replace(".", "")
            imp = imp.replace(".", "").replace("€", "").strip()
            if num.isdigit() and imp.isdigit():
                out[pad(num)] = int(imp) / 10  # RTVE da euros por billete (10 décimos)
        return out

    premios = {}
    with ThreadPoolExecutor(5) as ex:
        for parte in ex.map(pagina, range(0, 100000, 5000)):
            premios.update(parte)
    return {"fuente": "RTVE", "mayores": mayores, "premios": premios}


def elpais():
    t = get("https://api.elpais.com/ws/LoteriaNavidadPremiados?s=1").text
    j = json.loads(t[t.index("=") + 1:] if "=" in t else t)
    ts = j.get("timestamp")
    if ts and datetime.fromtimestamp(int(ts), timezone.utc).year != YEAR:
        raise RuntimeError("El País tiene datos de otro año")
    v = lambda k: pad(j[k]) if j.get(k) is not None and int(j[k]) >= 0 else None  # noqa: E731
    mayores = {"primero": v("numero1"), "segundo": v("numero2"), "tercero": v("numero3"),
               "cuartos": [x for x in (v("numero4"), v("numero5")) if x],
               "quintos": [x for x in (v(f"numero{k}") for k in range(6, 14)) if x]}
    return {"fuente": "El País", "mayores": mayores, "premios": {}}


def main():
    resultados = []
    for f in (selae, rtve, elpais):
        try:
            r = f()
            n = len(r["premios"]) + sum(1 for v in r["mayores"].values() if v)
            print(f"{r['fuente']}: {len(r['premios'])} números premiados")
            if n:
                resultados.append(r)
        except Exception as e:  # noqa: BLE001
            print(f"{f.__name__}: {e}")
    if not resultados:
        print("Ninguna fuente tiene datos todavía")
        return 0
    mejor = max(resultados, key=lambda r: len(r["premios"]))
    mayores = vacio()
    for r in resultados:  # completa los premios mayores con todas las fuentes
        for k, v in r["mayores"].items():
            if v and (not mayores[k] or (isinstance(v, list) and len(v) > len(mayores[k]))):
                mayores[k] = v
    # No hace falta guardar los reintegros (20 €): la web los calcula sola
    premios = {k: v for k, v in sorted(mejor["premios"].items()) if v != 20}
    datos = {"year": YEAR, "fuente": mejor["fuente"], "mayores": mayores, "premios": premios,
             "totalPremiados": len(mejor["premios"])}
    anterior = json.loads(SALIDA.read_text()) if SALIDA.exists() else {}
    anterior.pop("actualizado", None)
    if anterior == datos:
        print("Sin cambios")
        return 0
    if anterior.get("year") == YEAR and anterior.get("totalPremiados", 0) > datos["totalPremiados"]:
        print("Los datos nuevos tienen menos números que los guardados; no se sobrescriben")
        return 0
    datos["actualizado"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")))
    print("Guardado", SALIDA, "fuente", datos["fuente"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
