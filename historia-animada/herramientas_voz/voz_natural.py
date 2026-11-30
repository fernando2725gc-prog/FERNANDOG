"""Genera una narración natural con Chatterbox (multilingüe, licencia MIT) a partir de un guion.txt.

Uso:  .chatter/bin/python herramientas_voz/voz_natural.py GUION.txt REFERENCIA.wav SALIDA.wav

- Lee el guion frase a frase (los números se pasan a palabras para que la voz los lea bien).
- Mete pausas naturales: entre frases, más largas entre párrafos y tras preguntas, con algo de variación.
- Comprueba cada frase con faster-whisper y la repite (hasta 3 intentos) si no se entiende lo que debe decir.
- Guarda el progreso frase a frase en una carpeta junto a la salida, para poder reanudar si se corta.
"""
import difflib
import json
import os
import random
import re
import sys
import time
import unicodedata

import torch
import torchaudio
from num2words import num2words

guion, referencia, salida = sys.argv[1:4]
trozos_dir = salida + ".trozos"
os.makedirs(trozos_dir, exist_ok=True)
random.seed(7)
torch.set_num_threads(os.cpu_count() or 4)


def a_palabras(texto):
    return re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="es"), texto)


def normal(t):
    t = unicodedata.normalize("NFD", a_palabras(t).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z ñ]", " ", t).split()


def frases_de(parrafo):
    partes = re.split(r"(?<=[.!?…])\s+", parrafo.strip())
    return [p for p in partes if p]


parrafos = [p.strip() for p in open(guion, encoding="utf-8").read().split("\n\n") if p.strip()]
items = []
for ip, par in enumerate(parrafos):
    fs = frases_de(par)
    for jf, f in enumerate(fs):
        ultimo = jf == len(fs) - 1
        if ultimo:
            pausa = random.uniform(0.75, 1.0)
        elif f.endswith("?"):
            pausa = random.uniform(0.55, 0.7)
        else:
            pausa = random.uniform(0.32, 0.48)
        items.append({"texto": f, "pausa": round(pausa, 2)})

from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel

modelo = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
oido = WhisperModel("small", device="cpu", compute_type="int8")
SR = modelo.sr
t0 = time.time()
for i, it in enumerate(items):
    ruta = os.path.join(trozos_dir, f"{i:04d}.wav")
    if os.path.exists(ruta):
        continue
    objetivo = normal(it["texto"])
    mejor = None
    for intento in range(3):
        wav = modelo.generate(a_palabras(it["texto"]), language_id="es", audio_prompt_path=referencia,
                              exaggeration=0.5, cfg_weight=0.4, temperature=0.75)
        tmp = ruta + ".tmp.wav"
        torchaudio.save(tmp, wav, SR)
        segs, _ = oido.transcribe(tmp, language="es")
        oido_txt = normal(" ".join(s.text for s in segs))
        parecido = difflib.SequenceMatcher(None, objetivo, oido_txt).ratio()
        dur = wav.shape[-1] / SR
        # una frase demasiado larga para su texto suele ser un balbuceo o un trozo repetido
        demasiado_larga = dur > 0.75 * len(objetivo) + 2.5
        if mejor is None or (parecido > mejor[0] and not demasiado_larga):
            mejor = (parecido, tmp, intento)
            os.replace(tmp, ruta + ".mejor.wav")
        else:
            os.remove(tmp)
        if parecido >= 0.9 and not demasiado_larga:
            break
    os.replace(ruta + ".mejor.wav", ruta)
    hecho = i + 1
    resto = (time.time() - t0) / max(1, hecho) * (len(items) - hecho)
    print(f"{hecho}/{len(items)}  parecido {mejor[0]:.2f}  intentos {mejor[2] + 1}  quedan ~{resto / 60:.0f} min", flush=True)

# unir con las pausas, con fundidos cortos para que no haya chasquidos
piezas = []
for i, it in enumerate(items):
    w, sr = torchaudio.load(os.path.join(trozos_dir, f"{i:04d}.wav"))
    w = w.mean(0, keepdim=True)
    # recortar silencios de los bordes
    umbral = 0.01 * w.abs().max()
    voz = (w.abs() > umbral).nonzero()
    if len(voz):
        a, b = max(0, voz[0, 1].item() - int(0.03 * sr)), min(w.shape[-1], voz[-1, 1].item() + int(0.08 * sr))
        w = w[:, a:b]
    f = int(0.012 * sr)
    if w.shape[-1] > 2 * f:
        w[:, :f] *= torch.linspace(0, 1, f)
        w[:, -f:] *= torch.linspace(1, 0, f)
    piezas += [w, torch.zeros(1, int(it["pausa"] * sr))]
total = torch.cat(piezas, dim=-1)
torchaudio.save(salida, total, SR)
json.dump(items, open(salida + ".frases.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"LISTO {salida}: {total.shape[-1] / SR / 60:.1f} min", flush=True)
