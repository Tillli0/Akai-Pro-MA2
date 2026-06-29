import mido

from apc_ma2_bridge.translator import ApcToMa2Translator, TranslatorConfig


def test_note_on_passes_through_unchanged():
    translator = ApcToMa2Translator()
    msg = mido.Message("note_on", note=64, velocity=127, channel=0)

    result = translator.translate(msg)

    assert result == [msg]


def test_note_off_passes_through_unchanged():
    translator = ApcToMa2Translator()
    msg = mido.Message("note_off", note=64, velocity=0, channel=0)

    result = translator.translate(msg)

    assert result == [msg]


def test_control_change_becomes_note_on_with_value_as_velocity():
    translator = ApcToMa2Translator()
    msg = mido.Message("control_change", control=48, value=100, channel=0)

    result = translator.translate(msg)

    assert result == [mido.Message("note_on", note=48, velocity=100, channel=1)]


def test_control_change_zero_becomes_note_off():
    translator = ApcToMa2Translator()
    msg = mido.Message("control_change", control=48, value=0, channel=0)

    result = translator.translate(msg)

    assert result == [mido.Message("note_off", note=48, velocity=0, channel=1)]


def test_fader_notes_use_configured_channel_separate_from_buttons():
    translator = ApcToMa2Translator(TranslatorConfig(fader_channel_out=5))
    fader_msg = mido.Message("control_change", control=10, value=64, channel=0)
    button_msg = mido.Message("note_on", note=10, velocity=127, channel=0)

    fader_result = translator.translate(fader_msg)
    button_result = translator.translate(button_msg)

    assert fader_result[0].channel == 5
    assert button_result[0].channel == 0
    assert fader_result[0].note == button_result[0].note == 10


def test_max_velocity_control_change_is_clamped_to_valid_range():
    translator = ApcToMa2Translator()
    msg = mido.Message("control_change", control=56, value=127, channel=0)

    result = translator.translate(msg)

    assert result == [mido.Message("note_on", note=56, velocity=127, channel=1)]


def test_other_message_types_pass_through_unchanged():
    translator = ApcToMa2Translator()
    msg = mido.Message("pitchwheel", pitch=0, channel=0)

    result = translator.translate(msg)

    assert result == [msg]
