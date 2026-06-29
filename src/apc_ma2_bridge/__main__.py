from __future__ import annotations

import argparse

import mido


def list_ports() -> None:
    try:
        inputs = mido.get_input_names()
        outputs = mido.get_output_names()
    except Exception as exc:
        print(f"Fehler beim Abfragen der MIDI-Ports: {exc}")
        return

    print("MIDI-Eingaenge:")
    for name in inputs:
        print(f"  - {name}")
    print("MIDI-Ausgaenge:")
    for name in outputs:
        print(f"  - {name}")


def cli() -> None:
    parser = argparse.ArgumentParser(description="APC mini -> grandMA2 MIDI Bruecke")
    parser.add_argument(
        "--list-ports",
        action="store_true",
        help="Verfuegbare MIDI-Ports anzeigen und beenden (ohne GUI zu starten)",
    )
    args = parser.parse_args()

    if args.list_ports:
        list_ports()
        return

    from .gui import main as run_gui

    run_gui()


if __name__ == "__main__":
    cli()
