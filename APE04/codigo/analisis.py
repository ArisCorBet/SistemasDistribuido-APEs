"""
Fase 4: comparación entre el agente de IA y la regla fija.

Lee los CSV que genera main.py en la carpeta registros/, imprime una tabla
comparativa por escenario y guarda un gráfico en registros/comparacion.png.

Uso (desde la carpeta practica4):
    python analisis.py
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REGISTROS = os.path.join(BASE_DIR, "registros")

ESCENARIOS = [
    ("simultaneos", "Escenario 1\nPedidos simultáneos"),
    ("carga_alta", "Escenario 2\nCarga alta"),
]

COLOR_IA = "#257de0"
COLOR_REGLAS = "#f47230"
TEXTO = "#191919"
TEXTO_2 = "#666666"
GRID = "#e5e5e5"


def leer_csv(etiqueta, modo):
    ruta = os.path.join(REGISTROS, f"decisiones_{etiqueta}_{modo}.csv")
    if not os.path.exists(ruta):
        return None
    with open(ruta, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def numero(valor):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def resumen(filas):
    tiempos = [numero(f["tiempo_ms"]) for f in filas]
    esperas = [numero(f["espera_ms"]) for f in filas]
    cargas = [
        numero(f[c])
        for f in filas
        for c in ("carga_7001", "carga_7002")
        if numero(f[c]) is not None
    ]
    return {
        "n": len(filas),
        "decision": sum(tiempos) / len(tiempos),
        "espera": sum(esperas) / len(esperas),
        "espera_max": max(esperas),
        "w7001": sum(1 for f in filas if f["worker"] == "7001"),
        "w7002": sum(1 for f in filas if f["worker"] == "7002"),
        "carga_max": int(max(cargas)) if cargas else 0,
        "fallback": sum(1 for f in filas if f["origen"] == "fallback"),
    }


def coincidencias(filas_ia, filas_reglas):
    reglas = {f["id"]: f["worker"] for f in filas_reglas}
    iguales = sum(1 for f in filas_ia if reglas.get(f["id"]) == f["worker"])
    distintos = [f["id"] for f in filas_ia if reglas.get(f["id"]) != f["worker"]]
    return iguales, distintos


def imprimir_tabla(resultados):
    print("=" * 78)
    print("COMPARACIÓN IA vs REGLAS FIJAS")
    print("=" * 78)
    cab = f"{'Métrica':<34}{'IA':>14}{'Reglas':>14}"
    for etiqueta, nombre, ia, rg, igual, distintos in resultados:
        print(f"\n{nombre.replace(chr(10), ' - ')} ({ia['n']} pedidos)")
        print(cab)
        print("-" * 62)
        print(f"{'Decisión promedio (ms)':<34}{ia['decision']:>14.1f}{rg['decision']:>14.1f}")
        print(f"{'Espera promedio (ms)':<34}{ia['espera']:>14.1f}{rg['espera']:>14.1f}")
        print(f"{'Espera máxima (ms)':<34}{ia['espera_max']:>14.0f}{rg['espera_max']:>14.0f}")
        print(f"{'Pedidos al 7001 / 7002':<34}{str(ia['w7001']) + ' / ' + str(ia['w7002']):>14}"
              f"{str(rg['w7001']) + ' / ' + str(rg['w7002']):>14}")
        print(f"{'Carga máxima vista por el gateway':<34}{ia['carga_max']:>14}{rg['carga_max']:>14}")
        print(f"{'Decisiones por fallback':<34}{ia['fallback']:>14}{rg['fallback']:>14}")
        print(f"Decisiones iguales: {igual} de {ia['n']}"
              + (f" (distintas en los pedidos {', '.join(distintos)})" if distintos else ""))


def grafico(resultados):
    nombres = [r[1] for r in resultados]
    x = range(len(nombres))
    ancho = 0.36

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=150)
    paneles = [
        (ax1, "espera", "Espera promedio de un pedido (ms, escala log)", True),
        (ax2, "decision", "Tiempo promedio de decisión (ms)", False),
    ]
    for ax, clave, titulo, log in paneles:
        v_ia = [r[2][clave] for r in resultados]
        v_rg = [r[3][clave] for r in resultados]
        b1 = ax.bar([i - ancho / 2 - 0.01 for i in x], v_ia, ancho, color=COLOR_IA, label="IA (qwen2.5:7b)")
        b2 = ax.bar([i + ancho / 2 + 0.01 for i in x], v_rg, ancho, color=COLOR_REGLAS, label="Regla fija")
        if log:
            ax.set_yscale("log")
            ax.set_ylim(10, max(v_ia) * 4)
        else:
            ax.set_ylim(0, max(v_ia) * 1.25)
        for barras in (b1, b2):
            for b in barras:
                h = b.get_height()
                y = max(h, 10) if log else h
                ax.annotate(f"{h:,.1f}".replace(",", " "), (b.get_x() + b.get_width() / 2, y),
                            xytext=(0, 3), textcoords="offset points",
                            ha="center", va="bottom", fontsize=9, color=TEXTO)
        ax.set_title(titulo, fontsize=11, color=TEXTO, loc="left")
        ax.set_xticks(list(x))
        ax.set_xticklabels(nombres, fontsize=9, color=TEXTO)
        ax.tick_params(axis="y", labelsize=8, colors=TEXTO_2)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            ax.spines[lado].set_color(GRID)
    ax1.legend(frameon=False, fontsize=9, loc="upper right")
    fig.tight_layout()
    ruta = os.path.join(REGISTROS, "comparacion.png")
    fig.savefig(ruta)
    print(f"\nGráfico guardado en {ruta}")


def main():
    resultados = []
    for etiqueta, nombre in ESCENARIOS:
        ia = leer_csv(etiqueta, "ia")
        rg = leer_csv(etiqueta, "reglas")
        if not ia or not rg:
            print(f"Faltan los CSV de '{etiqueta}', se omite.")
            continue
        igual, distintos = coincidencias(ia, rg)
        resultados.append((etiqueta, nombre, resumen(ia), resumen(rg), igual, distintos))

    if not resultados:
        print("No hay datos para comparar.")
        return
    imprimir_tabla(resultados)
    grafico(resultados)


if __name__ == "__main__":
    main()
