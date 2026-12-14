
from collections import deque
import numpy as np


class SignalBuffer:

    def __init__(self, channels=16, sample_rate=125, seconds=10):
        self.channels = channels
        self.sample_rate = sample_rate
        self.max_samples = sample_rate * seconds

        self.data = deque(maxlen=self.max_samples)
        self.timestamps = deque(maxlen=self.max_samples)

    def add_samples(self, samples, timestamps=None):

        if samples is None:
            return

        samples = np.asarray(samples, dtype=np.float64)

        if samples.ndim != 2 or samples.shape[1] != self.channels:
            return

        if timestamps is None or len(timestamps) != len(samples):
            timestamps = np.arange(
                len(samples),
                dtype=float
            ) / self.sample_rate

        for sample, timestamp in zip(samples, timestamps):
            self.data.append(sample.copy())
            self.timestamps.append(float(timestamp))

    def get_data(self):

        if not self.data:
            return np.empty((0, self.channels))

        return np.asarray(self.data)

    def clear(self):
        self.data.clear()
        self.timestamps.clear()
