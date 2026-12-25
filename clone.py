"""Speak text in Venkat's cloned voice (zero-shot ZipVoice via sherpa-onnx, runs on CPU).
python3 clone.py "Text to say." out.wav [speed]
Needs ~/models/zipvoice: sherpa-onnx-zipvoice-distill-int8-zh-en-emilia, vocos_24khz.onnx, lexicon-en-us.txt
(all from github.com/k2-fsa/sherpa-onnx/releases) and voice/venkat-prompt.wav.
"""
import os, sys
import numpy as np, soundfile as sf, sherpa_onnx

D = os.path.expanduser("~/models/zipvoice")
M = f"{D}/sherpa-onnx-zipvoice-distill-int8-zh-en-emilia"
PROMPT_WAV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "venkat-prompt.wav")
PROMPT_TEXT = "If any answer is no, you're not buying leads. You're buying clicks."  # exact words in PROMPT_WAV


def tts():
    zv = sherpa_onnx.OfflineTtsZipvoiceModelConfig(
        tokens=f"{M}/tokens.txt", encoder=f"{M}/encoder.int8.onnx", decoder=f"{M}/decoder.int8.onnx",
        lexicon=f"{M}/lexicon.txt,{D}/lexicon-en-us.txt", vocoder=f"{D}/vocos_24khz.onnx")
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(zipvoice=zv, num_threads=2, provider="cpu"))
    assert cfg.validate(), "bad zipvoice config"
    return sherpa_onnx.OfflineTts(cfg)


def speak(engine, text, out, speed=1.0):
    p, sr = sf.read(PROMPT_WAV, dtype="float32")
    g = sherpa_onnx.GenerationConfig()
    g.reference_audio, g.reference_sample_rate, g.reference_text = p, sr, PROMPT_TEXT
    g.num_steps, g.speed = 8, speed
    a = engine.generate(text, g)
    assert len(a.samples) > a.sample_rate * 0.3, "no audio generated"
    sf.write(out, np.array(a.samples), a.sample_rate)
    return len(a.samples) / a.sample_rate


if __name__ == "__main__":
    print(round(speak(tts(), sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0), 2), "s")
