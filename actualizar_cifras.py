#!/usr/bin/env python3
"""Actualiza las cifras de marginpump.com y las publica.

  python3 actualizar_cifras.py ver
  python3 actualizar_cifras.py rubro 5 900            (cambia el valor del rubro 5)
  python3 actualizar_cifras.py agregar "English text" "Texto en español" 1200
  python3 actualizar_cifras.py quitar 5
  python3 actualizar_cifras.py publicar               (sube los cambios a la página)

El total de la página es SIEMPRE la suma de los rubros, así nunca se contradicen.
"""
import json, sys, subprocess, datetime, pathlib

AQUI = pathlib.Path(__file__).resolve().parent
ARCHIVO = AQUI / "cifras.json"

def cargar():
    return json.loads(ARCHIVO.read_text(encoding="utf-8"))

def guardar(d):
    d["actualizado"] = datetime.date.today().isoformat()
    ARCHIVO.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def ver(d):
    print(f"\nCifras de la página (actualizado {d['actualizado']}):\n")
    for i, r in enumerate(d["desglose"], 1):
        print(f"  {i}. {r['es']:<45} ${r['valor']:>10,}")
    print(f"  {'':<48}-----------")
    print(f"  {'TOTAL que se muestra':<48}${sum(r['valor'] for r in d['desglose']):>10,}\n")

def valor(txt):
    v = int(str(txt).replace("$", "").replace(",", ""))
    if v < 0 or v > 10_000_000:
        sys.exit(f"Valor fuera de rango: {v}")
    return v

def publicar():
    def git(*a):
        return subprocess.run(["git", *a], cwd=AQUI, capture_output=True, text=True)
    if git("status", "--porcelain").stdout.strip() == "":
        print("No hay cambios que publicar.")
        return
    d = cargar()
    total = sum(r["valor"] for r in d["desglose"])
    git("add", "cifras.json", "index.html")
    r = git("commit", "-m", f"Cifras: ${total:,} al {d['actualizado']}")
    if r.returncode != 0:
        sys.exit("Error en commit:\n" + r.stdout + r.stderr)
    r = git("push")
    if r.returncode != 0:
        sys.exit("Error al subir:\n" + r.stderr)
    print(f"Publicado: ${total:,}. En 1 o 2 minutos se ve en marginpump.com")

def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    d = cargar()
    cmd = a[0]
    if cmd == "ver":
        ver(d)
    elif cmd == "rubro" and len(a) == 3:
        i = int(a[1]) - 1
        if not 0 <= i < len(d["desglose"]):
            sys.exit("Ese número de rubro no existe. Usa: ver")
        antes = d["desglose"][i]["valor"]
        d["desglose"][i]["valor"] = valor(a[2])
        guardar(d); print(f"{d['desglose'][i]['es']}: ${antes:,} -> ${d['desglose'][i]['valor']:,}"); ver(d)
    elif cmd == "agregar" and len(a) == 4:
        d["desglose"].append({"en": a[1], "es": a[2], "valor": valor(a[3])})
        guardar(d); ver(d)
    elif cmd == "quitar" and len(a) == 2:
        i = int(a[1]) - 1
        if not 0 <= i < len(d["desglose"]):
            sys.exit("Ese número de rubro no existe. Usa: ver")
        q = d["desglose"].pop(i); guardar(d); print(f"Quitado: {q['es']}"); ver(d)
    elif cmd == "publicar":
        publicar()
    else:
        print(__doc__)

if __name__ == "__main__":
    main()
