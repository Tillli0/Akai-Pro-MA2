# APC mini -> grandMA2 MIDI Bruecke

Macht die Fader des Akai APC mini in **grandMA2 onPC** (Windows) genauso einfach
zuweisbar wie die Buttons: **Learn** in grandMA2 aktivieren, Fader bewegen oder
Button druecken -> fertig zugewiesen.

## Das Problem

grandMA2s "Remote Input Setup / MIDI Remotes" mit der **Learn**-Funktion reagiert
nur auf **MIDI-Note**-Nachrichten. Die Buttons und Pads des APC mini senden genau
das, deshalb funktionieren sie schon "out of the box" mit Learn. Die 9 Fader des
APC mini senden dagegen **MIDI Control Change (CC)** - und das ignoriert
grandMA2 beim Lernen vollstaendig. Bewegt man also einen Fader bei aktivem
Learn, passiert in grandMA2 nichts.

Dieses kleine Programm sitzt zwischen APC mini und grandMA2 und wandelt jede
CC-Nachricht eines Faders in eine Note-Nachricht um (Fader-Wert = Velocity).
Buttons/Pads werden unveraendert durchgereicht. grandMA2 sieht dadurch fuer
Fader **und** Buttons nur noch Notes - Learn funktioniert fuer beides gleich.

## Voraussetzungen

1. **Windows 11**, APC mini per USB angeschlossen (kein zusaetzlicher Treiber
   noetig, Windows erkennt es als normales MIDI-Geraet).
2. **Python 3.10 oder neuer**: https://www.python.org/downloads/
   Beim Installieren unbedingt **"Add python.exe to PATH"** anhaken.
3. **loopMIDI** (kostenlos, erzeugt einen virtuellen MIDI-Port, ueber den die
   Bruecke mit grandMA2 spricht): https://www.tobias-erichsen.de/software/loopmidi.html
   Nach der Installation einmal oeffnen und einen Port anlegen, z. B. mit dem
   Namen `APC2MA2` (Plus-Button -> Name eintragen -> Enter).

## Installation

In einer Eingabeaufforderung (`cmd` oder PowerShell) im Projektordner:

```bat
pip install -e .
```

Das installiert die Bruecke inklusive der MIDI-Bibliotheken (`mido`,
`python-rtmidi`).

## Benutzung

Starten mit:

```bat
apc-ma2-bridge
```

(Alternativ: `python -m apc_ma2_bridge`)

Es oeffnet sich ein kleines Fenster:

1. **MIDI-Eingang**: das APC mini auswaehlen (taucht meist automatisch
   vorausgewaehlt auf, da der Name "APC" enthaelt).
2. **MIDI-Ausgang**: den eben angelegten loopMIDI-Port auswaehlen (z. B.
   `APC2MA2`).
3. **Start** klicken. Im Log-Fenster erscheint jede Nachricht des APC mini
   zusammen mit der umgewandelten Nachricht, die an grandMA2 geschickt wird -
   praktisch auch zum Pruefen, ob alles ankommt.

Mit `apc-ma2-bridge --list-ports` lassen sich verfuegbare MIDI-Geraete auch
ohne GUI auflisten (hilfreich zur Fehlersuche).

## Einrichtung in grandMA2 onPC

1. Im Setup-Menu: **Setup -> Show -> Remote Input Setup -> MIDI Remotes**.
2. Als MIDI-Geraet den loopMIDI-Port auswaehlen (z. B. `APC2MA2`) - **nicht**
   das APC mini direkt, da die Bruecke dazwischen sitzt.
3. **Learn** aktivieren.
4. Einen Fader am APC mini bewegen oder einen Button/Pad druecken -> die
   passende Zeile (Note/Kanal) wird automatisch eingetragen, genau wie es bei
   normalen Buttons schon funktioniert hat.
5. Der Zeile die gewuenschte Funktion zuweisen (z. B. Executor, Page, Fader).
6. Fuer jeden weiteren Fader/Button wiederholen.

Da die Bruecke umgewandelte Fader-Nachrichten standardmaessig auf MIDI-Kanal 2
sendet und Buttons/Pads unveraendert auf ihrem Original-Kanal (meist Kanal 1)
durchlaesst, koennen sich Fader- und Button-Zuweisungen nicht gegenseitig
ueberschreiben, selbst wenn Note- und CC-Nummer zufaellig gleich sind.

## Fehlersuche

- **Kein Geraet in der Liste**: "Ports aktualisieren" klicken, ggf. APC mini
  neu einstecken bzw. loopMIDI-Port neu anlegen, dann erneut aktualisieren.
- **In grandMA2 passiert nichts**: Pruefen, ob in grandMA2 wirklich der
  loopMIDI-Port (nicht das APC mini) als MIDI-Geraet ausgewaehlt ist, und ob
  die Bruecke laeuft (Status "Aktiv" im Bruecken-Fenster) und im Log
  Nachrichten ankommen, wenn man am APC mini etwas bewegt.
- **Fehlermeldung beim Start der Bruecke**: Meist ist der gewaehlte Port schon
  von einem anderen Programm geoeffnet (z. B. laeuft grandMA2 onPC bereits mit
  diesem Port, oder eine zweite Instanz der Bruecke laeuft noch).

## Optional: eigenstaendige .exe bauen

Fuer eine Nutzung ganz ohne sichtbares Python-Fenster:

```bat
pip install pyinstaller
pyinstaller --onefile --windowed --name apc-ma2-bridge -m apc_ma2_bridge
```

Die fertige `apc-ma2-bridge.exe` liegt danach im Ordner `dist/`.

## Fuer Entwickler

Die eigentliche Umwandlungslogik (CC -> Note) ist bewusst von der MIDI-I/O und
der GUI getrennt und ueber Tests abgesichert:

```bat
pip install -e .
pip install pytest
pytest
```

- `src/apc_ma2_bridge/translator.py` - reine Uebersetzungslogik (kein I/O).
- `src/apc_ma2_bridge/bridge.py` - oeffnet die MIDI-Ports und verbindet
  Eingang, Uebersetzung und Ausgang.
- `src/apc_ma2_bridge/gui.py` - Tkinter-Oberflaeche.
