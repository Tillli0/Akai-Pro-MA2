"""CC-to-Note translation for grandMA2's MIDI Remote / Learn function.

grandMA2's MIDI Remote ("Setup > Show > Remote Input Setup > MIDI Remotes")
only reacts to MIDI Note On/Off messages. The Akai APC mini's buttons and
pads already send Notes, so they work with grandMA2's "Learn" out of the
box. Its 9 faders, however, send Control Change messages, which grandMA2
ignores entirely during Learn.

This module rewrites every incoming Control Change message into a Note
On/Off carrying the same value as velocity, so it becomes learnable just
like a button. The synthesized fader notes are placed on a separate output
MIDI channel from the passthrough notes, so a fader's CC number can never
collide with a button/pad note number on the same channel.
"""

from __future__ import annotations

from dataclasses import dataclass

import mido


@dataclass
class TranslatorConfig:
    fader_channel_out: int = 1  # 0-indexed mido channel (=  "MIDI channel 2")


class ApcToMa2Translator:
    def __init__(self, config: TranslatorConfig | None = None):
        self.config = config or TranslatorConfig()

    def translate(self, message: mido.Message) -> list[mido.Message]:
        if message.type == "control_change":
            note = message.control
            if message.value == 0:
                return [
                    mido.Message(
                        "note_off",
                        note=note,
                        velocity=0,
                        channel=self.config.fader_channel_out,
                    )
                ]
            return [
                mido.Message(
                    "note_on",
                    note=note,
                    velocity=message.value,
                    channel=self.config.fader_channel_out,
                )
            ]

        if message.type in ("note_on", "note_off"):
            return [message.copy()]

        return [message.copy()]
