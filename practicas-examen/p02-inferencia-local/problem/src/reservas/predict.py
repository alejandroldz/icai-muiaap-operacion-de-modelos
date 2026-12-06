"""CLI de inferencia (TU). Uso: uv run predecir --input ejemplos/reserva.json"""
import argparse
import json
import sys
from reservas.inference import predecir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Riesgo de cancelacion de una reserva")
    parser.add_argument("--input", required=True, help="Fichero JSON con la reserva")
    args = parser.parse_args(argv)

    try:
        with open(args.input, "r", encoding="utf-8") as fichero:
            datos = json.load(fichero)
        if not isinstance(datos, dict):
            raise ValueError("El contenido JSON debe ser un objeto")
        result = predecir(datos)
        print(json.dumps(result))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
