import os
import subprocess
import tempfile

import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from scipy.signal import resample_poly
from faster_whisper import WhisperModel


WHISPER_SAMPLE_RATE = 16000
RECORD_SECONDS = 6

WHISPER_MODEL = "tiny"

VOICE_MODEL = os.path.expanduser(
    "~/jinx/voices/en_US-lessac-medium.onnx"
)

PIPER_COMMAND = "piper"

_model = None


def get_whisper():

    global _model

    if _model is None:

        print(
            "[VOICE] Loading Whisper model..."
        )

        _model = WhisperModel(
            WHISPER_MODEL,
            device="cpu",
            compute_type="int8"
        )

    return _model


def speak(text):

    if not text:
        return

    text = str(text).strip()

    if not text:
        return

    print(
        f"\n[JINX VOICE] {text}\n"
    )

    if not os.path.isfile(
        VOICE_MODEL
    ):

        print(
            "[VOICE ERROR] "
            f"Voice model not found: {VOICE_MODEL}"
        )

        return

    temp_file = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as file:

            temp_file = file.name

        process = subprocess.run(
            [
                PIPER_COMMAND,
                "--model",
                VOICE_MODEL,
                "--output_file",
                temp_file
            ],
            input=text,
            text=True,
            capture_output=True,
            timeout=60
        )

        if process.returncode != 0:

            print(
                "[VOICE ERROR] "
                "Piper failed:"
            )

            if process.stderr:

                print(
                    process.stderr
                )

            return

        subprocess.run(
            [
                "aplay",
                "-q",
                temp_file
            ],
            check=False,
            timeout=60
        )

    except FileNotFoundError as e:

        print(
            f"[VOICE ERROR] "
            f"Required command not found: {e}"
        )

    except subprocess.TimeoutExpired:

        print(
            "[VOICE ERROR] "
            "Voice playback timed out."
        )

    except Exception as e:

        print(
            f"[VOICE ERROR] {e}"
        )

    finally:

        if (
            temp_file
            and os.path.exists(temp_file)
        ):

            os.remove(
                temp_file
            )


def get_input_device():

    try:

        device = sd.query_devices(
            kind="input"
        )

        print(
            "[VOICE] Input device:"
        )

        print(
            f"         {device['name']}"
        )

        print(
            f"         Sample rate: "
            f"{device['default_samplerate']}"
        )

        print(
            f"         Channels: "
            f"{device['max_input_channels']}"
        )

        return device

    except Exception as e:

        print(
            f"[VOICE ERROR] "
            f"Could not find input device: {e}"
        )

        return None


def record_audio():

    device = get_input_device()

    if device is None:

        return None

    input_rate = int(
        device["default_samplerate"]
    )

    print()
    print(
        "[VOICE] Listening..."
    )

    print(
        "[VOICE] Speak now."
    )

    try:

        audio = sd.rec(
            int(
                RECORD_SECONDS
                * input_rate
            ),
            samplerate=input_rate,
            channels=1,
            dtype="float32"
        )

        sd.wait()

        audio = audio.flatten()

        peak = np.max(
            np.abs(audio)
        )

        if peak > 0:

            audio = (
                audio / peak
            ) * 0.95

        if input_rate != WHISPER_SAMPLE_RATE:

            audio = resample_poly(
                audio,
                WHISPER_SAMPLE_RATE,
                input_rate
            )

        audio = np.asarray(
            audio,
            dtype=np.float32
        )

        rms = float(
            np.sqrt(
                np.mean(
                    np.square(audio)
                )
            )
        )

        print(
            f"[VOICE] Audio level: "
            f"{rms:.6f}"
        )

        if rms < 0.001:

            print(
                "[VOICE] WARNING: "
                "Audio level is extremely low."
            )

        print(
            f"[VOICE] Captured "
            f"{len(audio)} samples."
        )

        return audio

    except Exception as e:

        print(
            f"[VOICE ERROR] "
            f"Recording failed: {e}"
        )

        return None


def transcribe_audio(audio):

    if audio is None:

        return None

    temp_file = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as file:

            temp_file = file.name

        pcm_audio = np.clip(
            audio,
            -1.0,
            1.0
        )

        pcm_audio = (
            pcm_audio * 32767
        ).astype(
            np.int16
        )

        write(
            temp_file,
            WHISPER_SAMPLE_RATE,
            pcm_audio
        )

        model = get_whisper()

        segments, info = model.transcribe(
            temp_file,
            beam_size=1,
            vad_filter=False,
            language="en"
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        if not text:

            return None

        return text

    except Exception as e:

        print(
            f"[VOICE ERROR] "
            f"Transcription failed: {e}"
        )

        return None

    finally:

        if (
            temp_file
            and os.path.exists(temp_file)
        ):

            os.remove(
                temp_file
            )


def listen():

    audio = record_audio()

    if audio is None:

        return None

    text = transcribe_audio(
        audio
    )

    if text:

        print(
            f"[YOU] {text}"
        )

    else:

        print(
            "[VOICE] I didn't catch that."
        )

    return text
