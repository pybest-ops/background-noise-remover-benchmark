#!/usr/bin/env python3
"""
Reproducible no-reference acoustic metrics for comparing background noise removers.

Computes on 50 ms mono 48 kHz frames:
  - noise_floor_db   : 10th-percentile frame RMS (residual noise in speech pauses)
  - speech_level_db  : 95th-percentile frame RMS (peak speech level)
  - snr_gap_db       : speech_level_db - noise_floor_db
  - hf_above_4khz_db : spectral energy ratio > 4 kHz in the loudest 30% of frames
                       (detects muffled consonants caused by over-suppression)

Usage:
  python3 scripts/measure_noise_floor.py original.wav cleaned_a.wav cleaned_b.wav
"""

import argparse
import os
import subprocess
import sys
import numpy as np

SAMPLE_RATE = 48000
FRAME_SAMPLES = 2400  # 50 ms at 48 kHz


def load_mono_48k(path: str) -> np.ndarray:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        path,
        "-ac",
        "1",
        "-ar",
        str(SAMPLE_RATE),
        "-f",
        "f32le",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {path}: {proc.stderr.decode(errors='replace')}")
    samples = np.frombuffer(proc.stdout, dtype=np.float32)
    if samples.size < FRAME_SAMPLES:
        raise ValueError(f"Audio too short (<50 ms): {path}")
    return samples


def measure(samples: np.ndarray) -> dict[str, float]:
    n_frames = len(samples) // FRAME_SAMPLES
    frames = samples[: n_frames * FRAME_SAMPLES].reshape(n_frames, FRAME_SAMPLES)
    energy = (frames ** 2).mean(axis=1)
    rms_db = 10.0 * np.log10(energy + 1e-12)

    noise_floor = float(np.percentile(rms_db, 10))
    speech_level = float(np.percentile(rms_db, 95))

    # Loudest 30% of frames represent active speech; measure >4 kHz consonant energy share
    active_frames = frames[energy >= np.percentile(energy, 70)]
    windowed = active_frames * np.hanning(FRAME_SAMPLES)
    power = np.abs(np.fft.rfft(windowed, axis=1)) ** 2
    freqs = np.fft.rfftfreq(FRAME_SAMPLES, 1.0 / SAMPLE_RATE)
    hf_ratio = float(10.0 * np.log10((power[:, freqs > 4000.0].sum() + 1e-12) / (power.sum() + 1e-12)))

    return {
        "noise_floor_db": noise_floor,
        "speech_level_db": speech_level,
        "snr_gap_db": speech_level - noise_floor,
        "hf_above_4khz_db": hf_ratio,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure noise floor and >4 kHz speech brightness across audio files.")
    parser.add_argument("files", nargs="+", help="Paths to audio/video files to compare (e.g., original.wav cleaned.wav)")
    args = parser.parse_args()

    print(f"{'File':<36} {'Noise floor':>12} {'Speech lvl':>11} {'Gap':>8} {'>4kHz HF':>10}")
    print("-" * 82)
    for path in args.files:
        if not os.path.exists(path):
            print(f"Missing file: {path}", file=sys.stderr)
            return 1
        m = measure(load_mono_48k(path))
        name = os.path.basename(path)
        print(
            f"{name:<36} {m['noise_floor_db']:>9.1f} dB {m['speech_level_db']:>8.1f} dB "
            f"{m['snr_gap_db']:>5.1f} dB {m['hf_above_4khz_db']:>7.1f} dB"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
