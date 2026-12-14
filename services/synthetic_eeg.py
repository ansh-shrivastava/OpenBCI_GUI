from pylsl import StreamInfo
from pylsl import StreamOutlet

import numpy as np
import time

# ==========================================
# SETTINGS
# ==========================================

STREAM_NAME = "obci_eeg1"

CHANNELS = 16

SAMPLE_RATE = 125

# ==========================================
# CREATE LSL STREAM
# ==========================================

info = StreamInfo(
    STREAM_NAME,
    "EEG",
    CHANNELS,
    SAMPLE_RATE,
    "float32",
    "synthetic_cyton_daisy"
)

outlet = StreamOutlet(info)

print("\nSynthetic EEG Stream Started")
print(f"Channels: {CHANNELS}")
print(f"Sample Rate: {SAMPLE_RATE} Hz\n")

# ==========================================
# TIME VARIABLES
# ==========================================

start_time = time.time()

sample_interval = 1.0 / SAMPLE_RATE

sample_count = 0

# ==========================================
# MAIN LOOP
# ==========================================

while True:

    t = time.time() - start_time

    sample = []

    for ch in range(CHANNELS):

        alpha = np.sin(
            2 * np.pi * 10 * t
        )

        beta = 0.5 * np.sin(
            2 * np.pi * 20 * t
        )

        noise = np.random.normal(
            0,
            0.2
        )

        value = (
            alpha +
            beta +
            noise +
            ch * 0.5
        )

        sample.append(
            np.float32(value)
        )

    outlet.push_sample(sample)

    sample_count += 1

    if sample_count % SAMPLE_RATE == 0:

        print(
            f"Samples Sent: {sample_count}"
        )

    time.sleep(sample_interval)