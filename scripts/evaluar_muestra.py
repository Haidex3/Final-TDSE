"""Compara promo_mostrada con regla_pos en la muestra de transacciones."""
import csv
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "data" / "transacciones_muestra.csv"
SIN_DATO = "Sin dato"


def clasificar(fila: dict) -> str:
    if SIN_DATO in (fila["promo_mostrada"], fila["regla_pos"]):
        return "SIN DATO"
    return "COINCIDE" if fila["promo_mostrada"] == fila["regla_pos"] else "DIFIERE"


def main() -> None:
    with RUTA.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))

    print(f"{'ID':<6}{'TIENDA':<8}{'CANAL':<7}{'MOSTRADA':<10}{'REGLA POS':<11}COMPARACIÓN")
    recuento = {"COINCIDE": 0, "DIFIERE": 0, "SIN DATO": 0}
    for fila in filas:
        estado = clasificar(fila)
        recuento[estado] += 1
        print(f"{fila['id']:<6}{fila['tienda']:<8}{fila['canal']:<7}"
              f"{fila['promo_mostrada']:<10}{fila['regla_pos']:<11}{estado}")

    print(f"\nCoinciden: {recuento['COINCIDE']} | Difieren: {recuento['DIFIERE']} "
          f"| Sin dato: {recuento['SIN DATO']}")
    print("Muestra de 12 registros: indicio, no una tasa de la empresa.")


if __name__ == "__main__":
    main()
