"""Opens the configured MIDI ports and streams translated messages."""

from __future__ import annotations

from typing import Callable, Optional

import mido

from .translator import ApcToMa2Translator, TranslatorConfig

OnMessage = Callable[[mido.Message, list[mido.Message]], None]


class Bridge:
    def __init__(
        self,
        input_name: str,
        output_name: str,
        fader_channel_out: int = 1,
        on_message: Optional[OnMessage] = None,
    ):
        self.input_name = input_name
        self.output_name = output_name
        self.translator = ApcToMa2Translator(TranslatorConfig(fader_channel_out=fader_channel_out))
        self.on_message = on_message
        self._inport = None
        self._outport = None

    def start(self) -> None:
        self._outport = mido.open_output(self.output_name)
        self._inport = mido.open_input(self.input_name, callback=self._handle_message)

    def _handle_message(self, message: mido.Message) -> None:
        translated = self.translator.translate(message)
        for out_msg in translated:
            self._outport.send(out_msg)
        if self.on_message:
            self.on_message(message, translated)

    def stop(self) -> None:
        if self._inport is not None:
            self._inport.close()
            self._inport = None
        if self._outport is not None:
            self._outport.close()
            self._outport = None
