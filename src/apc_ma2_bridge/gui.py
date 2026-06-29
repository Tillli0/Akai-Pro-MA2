"""Tkinter GUI for the APC mini -> grandMA2 MIDI bridge."""

from __future__ import annotations

import queue
import tkinter as tk
from tkinter import scrolledtext, ttk

import mido

from .bridge import Bridge

APP_TITLE = "APC mini -> grandMA2 MIDI Bruecke"


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.bridge: Bridge | None = None
        self.log_queue: queue.Queue[str] = queue.Queue()

        self._build_widgets()
        self._refresh_ports()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(50, self._drain_log_queue)

    def _build_widgets(self) -> None:
        pad = {"padx": 8, "pady": 4}

        frame = ttk.Frame(self.root)
        frame.pack(fill="x", **pad)

        ttk.Label(frame, text="MIDI-Eingang (APC mini):").grid(row=0, column=0, sticky="w")
        self.input_var = tk.StringVar()
        self.input_combo = ttk.Combobox(frame, textvariable=self.input_var, state="readonly", width=45)
        self.input_combo.grid(row=0, column=1, sticky="ew")

        ttk.Label(frame, text="MIDI-Ausgang (virtueller Port fuer grandMA2):").grid(row=1, column=0, sticky="w")
        self.output_var = tk.StringVar()
        self.output_combo = ttk.Combobox(frame, textvariable=self.output_var, state="readonly", width=45)
        self.output_combo.grid(row=1, column=1, sticky="ew")

        ttk.Label(frame, text="Fader-Ausgangskanal (1-16):").grid(row=2, column=0, sticky="w")
        self.channel_var = tk.IntVar(value=2)
        self.channel_spin = ttk.Spinbox(frame, from_=1, to=16, textvariable=self.channel_var, width=5)
        self.channel_spin.grid(row=2, column=1, sticky="w")

        frame.columnconfigure(1, weight=1)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", **pad)

        self.refresh_btn = ttk.Button(btn_frame, text="Ports aktualisieren", command=self._refresh_ports)
        self.refresh_btn.pack(side="left")

        self.start_stop_btn = ttk.Button(btn_frame, text="Start", command=self._toggle_bridge)
        self.start_stop_btn.pack(side="left", padx=8)

        self.clear_log_btn = ttk.Button(btn_frame, text="Log leeren", command=self._clear_log)
        self.clear_log_btn.pack(side="left")

        self.status_var = tk.StringVar(value="Gestoppt")
        ttk.Label(self.root, textvariable=self.status_var).pack(anchor="w", **pad)

        self.log_text = scrolledtext.ScrolledText(self.root, height=20, width=100, state="disabled")
        self.log_text.pack(fill="both", expand=True, **pad)

    def _refresh_ports(self) -> None:
        try:
            inputs = mido.get_input_names()
            outputs = mido.get_output_names()
        except Exception as exc:
            self._log(f"Fehler beim Abfragen der MIDI-Ports: {exc}")
            return

        self.input_combo["values"] = inputs
        self.output_combo["values"] = outputs

        if inputs and not self.input_var.get():
            apc_candidates = [name for name in inputs if "apc" in name.lower()]
            self.input_var.set(apc_candidates[0] if apc_candidates else inputs[0])
        if outputs and not self.output_var.get():
            loop_candidates = [name for name in outputs if "loop" in name.lower()]
            self.output_var.set(loop_candidates[0] if loop_candidates else outputs[0])

    def _toggle_bridge(self) -> None:
        if self.bridge is None:
            self._start_bridge()
        else:
            self._stop_bridge()

    def _start_bridge(self) -> None:
        input_name = self.input_var.get()
        output_name = self.output_var.get()
        if not input_name or not output_name:
            self._log("Bitte zuerst MIDI-Eingang und -Ausgang auswaehlen.")
            return

        try:
            channel_out = int(self.channel_var.get()) - 1
        except (TypeError, ValueError):
            channel_out = 1

        try:
            bridge = Bridge(
                input_name,
                output_name,
                fader_channel_out=channel_out,
                on_message=self._on_bridge_message,
            )
            bridge.start()
        except Exception as exc:
            self._log(f"Fehler beim Starten: {exc}")
            return

        self.bridge = bridge
        self.status_var.set(f"Aktiv: {input_name} -> {output_name}")
        self.start_stop_btn.config(text="Stop")
        self.input_combo.config(state="disabled")
        self.output_combo.config(state="disabled")
        self._log(f"Bruecke gestartet: '{input_name}' -> '{output_name}' (Fader-Kanal {channel_out + 1})")

    def _stop_bridge(self) -> None:
        if self.bridge is not None:
            self.bridge.stop()
            self.bridge = None
        self.status_var.set("Gestoppt")
        self.start_stop_btn.config(text="Start")
        self.input_combo.config(state="readonly")
        self.output_combo.config(state="readonly")
        self._log("Bruecke gestoppt.")

    def _on_bridge_message(self, raw_message: mido.Message, translated_messages: list[mido.Message]) -> None:
        translated_str = ", ".join(str(m) for m in translated_messages)
        self.log_queue.put(f"{raw_message}  =>  {translated_str}")

    def _drain_log_queue(self) -> None:
        while True:
            try:
                line = self.log_queue.get_nowait()
            except queue.Empty:
                break
            self._log(line)
        self.root.after(50, self._drain_log_queue)

    def _log(self, line: str) -> None:
        self.log_text.config(state="normal")
        self.log_text.insert("end", line + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def _clear_log(self) -> None:
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.config(state="disabled")

    def _on_close(self) -> None:
        self._stop_bridge()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
