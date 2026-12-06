"""Bounded, offline acoustic prominence evidence for an externally aligned English transcript."""
from array import array
from hashlib import sha256
from io import BytesIO
import argparse
import json
import math
from pathlib import Path
import re
from statistics import median
import sys
import wave

from .paragraph_rc4 import rule

SCHEMA = "scl.prosody.rc4/1"
_MAX_BYTES = 2_450_000
_MAX_MS = 20_000
_WORD = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")
_TOKEN_CHARS = re.compile(r"[A-Za-z0-9 .,;?!:'’\"\-\t\r\n]+\Z")
# Local engineering thresholds, not phonological laws or trained probabilities.
_THRESHOLD = (2.5, 0.32, 3.5)  # pitch semitones, normalized-duration fraction, dB
_CORRELATION = 0.66


def _check(value, message):
    if not value:
        raise ValueError(message)


def _digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                             separators=(",", ":")).encode()).hexdigest()


def _decode(blob):
    _check(type(blob) is bytes and 44 <= len(blob) <= _MAX_BYTES, "expected a bounded PCM WAV file")
    try:
        with wave.open(BytesIO(blob), "rb") as f:
            rate, count = f.getframerate(), f.getnframes()
            _check(f.getcomptype() == "NONE" and f.getnchannels() == 1 and f.getsampwidth() == 2,
                   "expected mono 16-bit PCM WAV")
            _check(8_000 <= rate <= 48_000 and 0 < count * 1000 <= _MAX_MS * rate,
                   "expected at most 20 seconds at 8–48 kHz")
            pcm = f.readframes(count)
            _check(len(pcm) == count * 2, "truncated PCM WAV")
    except (wave.Error, EOFError) as exc:
        raise ValueError("invalid PCM WAV") from exc
    samples = array("h", pcm)
    if sys.byteorder != "little":
        samples.byteswap()
    return rate, samples


def _word_spans(transcript, n, rate):
    _check(type(transcript) is dict and set(transcript) == {"language", "text", "words"},
           "expected language, exact text, and word intervals")
    _check(transcript["language"] == "en", "the acoustic prominence pilot supports English only")
    text, words = transcript["text"], transcript["words"]
    _check(type(text) is str and 1 <= len(text) <= 1000 and _TOKEN_CHARS.fullmatch(text),
           "expected bounded English text using the documented characters")
    tokens = list(_WORD.finditer(text))
    _check(type(words) is list and 1 <= len(words) == len(tokens) <= 32,
           "every word must have one explicit timing interval")
    out, cursor = [], 0
    for token, word in zip(tokens, words):
        _check(type(word) is dict and set(word) == {"start", "end", "start_ms", "end_ms"}
               and all(type(v) is int for v in word.values()), "invalid word alignment record")
        a, b = word["start_ms"], word["end_ms"]
        _check((word["start"], word["end"]) == token.span(), "word offsets do not match the original text")
        _check(cursor <= a < b and b * rate <= n * 1000 and 60 <= b - a <= 1800,
               "word times overlap, exceed audio, or fall outside 60–1800 ms")
        cursor = b
        out.append({**word, "text": token.group()})
    return out


def _pitch_frame(values, rate):
    """Short-window normalized autocorrelation; return pitch and quality or None."""
    average = sum(values) / len(values)
    y = [s - average for s in values]
    if sum(s*s for s in y) / len(y) < 110**2:
        return None
    lo = max(2, math.floor(rate / 420))
    hi = min(math.ceil(rate / 70), len(y)//2 - 2)
    if hi <= lo + 2:
        return None
    def corr(lag):
        cross = norm_a = norm_b = 0.0
        for i in range(len(y) - lag):
            a, b = y[i], y[i+lag]
            cross += a*b
            norm_a += a*a
            norm_b += b*b
        return cross / math.sqrt(norm_a*norm_b) if norm_a and norm_b else 0.0
    r = [corr(k) for k in range(lo-1, hi+2)]
    peaks = [(k, r[k-lo+1]) for k in range(lo,hi+1)
             if r[k-lo+1] >= r[k-lo] and r[k-lo+1] > r[k-lo+2] and r[k-lo+1] >= _CORRELATION]
    if not peaks:
        return None
    best = max(v for _,v in peaks)
    k, q = next((k,q) for k,q in peaks if q >= best - 0.04)
    left, right = r[k-lo], r[k-lo+2]
    denom = 2*(left - 2*q + right)
    shift = max(-0.5,min(0.5,(left-right)/denom)) if denom else 0.0
    frequency = rate / (k + shift)
    if not 70 <= frequency <= 420:
        return None
    return frequency, q


def _acoustics(pcm, rate, word):
    a,b = (word[k]*rate//1000 for k in ("start_ms","end_ms"))
    seq = pcm[a:b]
    _check(bool(seq), "empty aligned sample range")
    center = sum(seq)/len(seq)
    rms = math.sqrt(sum((x-center)**2 for x in seq)/len(seq))
    db = 20*math.log10(max(rms,1)/32768)
    clipped = sum(abs(x)>=32760 for x in seq)/len(seq)
    shrink = max(1,rate//7600)
    reduced = [sum(seq[j:j+shrink])/shrink for j in range(0,len(seq)-shrink+1,shrink)]
    arate = rate/shrink
    width = int(arate*0.04)
    stride = int(arate*0.036)
    attempts = [reduced[i:i+width] for i in range(0,len(reduced)-width+1,stride)]
    voiced = [f for frame in attempts if (f := _pitch_frame(frame,arate)) is not None]
    # A single periodic window is insufficient; avoid promoting unvoiced or noisy words.
    fit = len(voiced) >= 2 and len(voiced)*2 >= len(attempts) and db > -50 and clipped <= 0.005
    return dict(duration_ms=word["end_ms"]-word["start_ms"],
                rms_dbfs=round(db,2), pitch_hz=round(median(f[0] for f in voiced),2) if fit else None,
                voiced_frames=len(voiced), analyzed_frames=len(attempts),
                clip_fraction=round(clipped,5), reliable_for_pilot=fit)


def _features(words, audio):
    reliable = [(w,f) for w,f in zip(words,audio) if f["reliable_for_pilot"]]
    if len(reliable) < 4:
        return None, []
    def length(w):
        return len(re.sub("[^a-z0-9]","",w["text"].lower()))
    def normalized_duration(w,f):
        # A mild character-length correction is a pilot heuristic, not syllable timing.
        return f["duration_ms"]/math.sqrt(length(w))
    reference = (median(f["pitch_hz"] for _,f in reliable),
                 median(normalized_duration(w,f) for w,f in reliable),
                 median(f["rms_dbfs"] for _,f in reliable))
    ranked=[]
    for i,(w,f) in enumerate(zip(words,audio)):
        if not f["reliable_for_pilot"]:
            continue
        deltas = (12*math.log2(f["pitch_hz"]/reference[0]),
                  normalized_duration(w,f)/reference[1]-1,
                  f["rms_dbfs"]-reference[2])
        cues = dict(zip(("pitch_semitones", "length_adjusted_duration_fraction", "rms_db"),
                        (round(x,4) for x in deltas)))
        supported = [name for (name,x),threshold in zip(zip(cues,deltas),_THRESHOLD) if x >= threshold]
        score = sum(max(0,min(3,x/t)) for x,t in zip(deltas,_THRESHOLD))
        ranked.append(dict(word_index=i, span=w, relative_cues=cues, supporting_cues=supported,
                           rank=round(score,4)))
    ranked.sort(key=lambda x:(-x["rank"],x["word_index"]))
    return dict(pitch_hz=round(reference[0],2),length_adjusted_duration=round(reference[1],3),
                rms_dbfs=round(reference[2],2),reliable_words=len(reliable)),ranked


def analyze(wav_bytes, transcript):
    """Return review-only evidence. The supplied alignment is validated structurally, not by ASR."""
    rate, pcm = _decode(wav_bytes)
    words = _word_spans(transcript,len(pcm),rate)
    audio = [_acoustics(pcm,rate,word) for word in words]
    reference,ranked = _features(words,audio)
    strong = [item for item in ranked if len(item["supporting_cues"]) >= 2]
    margin = round(ranked[0]["rank"] - ranked[1]["rank"],4) if len(ranked) >= 2 else None
    winner_clear = bool(strong and len(strong)==1 and ranked[0]==strong[0]
                        and margin is not None and margin>=0.65)
    signals = dict(aligned=True,enough_cues=bool(strong),distinct=winner_clear)
    admitted = rule("prosody_contrast_supported", **signals)
    _check(not rule("prosody_implies_exclusive", inferred=True, explicit=False),
           "native prosody boundary changed; refusing to interpret acoustic evidence")
    decision = "contrast_candidate" if admitted else "ambiguous" if strong else "abstain"
    chosen = strong[:1] if decision == "contrast_candidate" else []
    if decision == "ambiguous":
        # Report supported alternatives and nearby contenders, never fillers.
        chosen = [item for item in ranked if len(item["supporting_cues"]) >= 2
                  or item["supporting_cues"] and ranked[0]["rank"] - item["rank"] < 0.65][:4]
    report = dict(schema=SCHEMA,state="review_only",decision=decision,language="en",
                  source_text=transcript["text"],audio_sha256=sha256(wav_bytes).hexdigest(),
                  alignment_digest=_digest(transcript),alignment="externally supplied; structurally validated, not ASR",
                  audio_format={"rate_hz":rate,"channels":1,"sample_bits":16,"duration_ms":round(1000*len(pcm)/rate,2)},
                  word_evidence=[dict(span=w,acoustics=f) for w,f in zip(words,audio)],
                  reference=reference,rank_margin=margin,
                  possible_prominence=chosen,native_rule_inputs=signals,exclusive=False,
                  boundary="Acoustic evidence can suggest prominence, not exclusivity, meaning, speaker identity or authorization.",
                  method="English same-utterance median; local heuristic thresholds, not a calibrated probability")
    return {**report,"report_digest":_digest(report)}


def verify_report(report, wav_bytes, transcript):
    try:
        return type(report) is dict and _digest(report) == _digest(analyze(wav_bytes,transcript))
    except (ValueError,KeyError,TypeError,OverflowError):
        return False


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("wav",type=Path)
    cli.add_argument("alignment",type=Path)
    a=cli.parse_args(argv)
    def unique(pairs):
        result={}
        for k,v in pairs:
            _check(k not in result, "duplicate alignment field")
            result[k]=v
        return result
    try:
        with a.wav.open("rb") as f:
            wav=f.read(_MAX_BYTES+1)
        with a.alignment.open("rb") as f:
            raw=f.read(32_769)
        _check(len(raw)<=32_768,"alignment file exceeds bound")
        transcript=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        report=analyze(wav,transcript)
    except (OSError, ValueError, UnicodeError, KeyError) as e:
        cli.exit(2,json.dumps({"state":"invalid","reason":str(e)},ensure_ascii=False)+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
