
from pathlib import Path
from datetime import datetime
import csv
import threading
import time

from pylsl import StreamInlet, resolve_byprop


class EEGRecorder:
    """Threaded LSL EEG recorder that writes CSV incrementally."""

    def __init__(self, stream_name="obci_eeg1"):
        self.stream_name = stream_name
        self.inlet = None
        self.stream_info = None

        self.recording = False
        self.recording_dir = None
        self.csv_path = None

        self._thread = None
        self._stop_event = threading.Event()
        self._file = None
        self._writer = None
        self._lock = threading.Lock()
        self._error = None

        self.output_root = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "recordings"
        )

    def connect(self, stream_info=None, timeout=5):
        """Connect to an existing stream or resolve it by name."""

        if self.inlet is not None:
            return True

        if stream_info is None:
            streams = resolve_byprop(
                "name",
                self.stream_name,
                timeout=timeout
            )
            if not streams:
                raise RuntimeError(
                    f"LSL stream '{self.stream_name}' not found."
                )
            stream_info = streams[0]

        self.stream_info = stream_info
        self.inlet = StreamInlet(
            stream_info,
            max_buflen=60,
            recover=True
        )
        return True

    def start(self, stream_info=None):
        """Start a new recording in a unique folder."""

        with self._lock:
            if self.recording:
                return self.recording_dir

            if self.inlet is None:
                self.connect(stream_info=stream_info)

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            self.recording_dir = self.output_root / (
                f"recording_{timestamp}"
            )
            self.recording_dir.mkdir(
                parents=True,
                exist_ok=False
            )

            self.csv_path = self.recording_dir / "raw_eeg.csv"

            self._file = open(
                self.csv_path,
                "w",
                newline="",
                encoding="utf-8"
            )

            channel_count = self.stream_info.channel_count()

            self._writer = csv.writer(self._file)
            self._writer.writerow(
                ["timestamp"] +
                [f"CH{i + 1}" for i in range(channel_count)]
            )

            self._file.flush()
            self._error = None
            self._stop_event.clear()
            self.recording = True

            self._thread = threading.Thread(
                target=self._record_loop,
                daemon=True,
                name="EEGRecorderThread"
            )
            self._thread.start()

            return self.recording_dir

    def _record_loop(self):
        """Pull EEG chunks and write them directly to disk."""

        try:
            while not self._stop_event.is_set():
                samples, timestamps = self.inlet.pull_chunk(
                    timeout=0.2,
                    max_samples=256
                )

                if not timestamps:
                    continue

                rows = []

                for sample, timestamp in zip(samples, timestamps):
                    rows.append(
                        [timestamp] + list(sample)
                    )

                if rows and self._writer:
                    self._writer.writerows(rows)
                    self._file.flush()

        except Exception as exc:
            self._error = str(exc)
            print(f"[Recorder] Error: {exc}")

        finally:
            self.recording = False

    def stop(self):
        """Stop recording and close the CSV file."""

        self._stop_event.set()

        if self._thread is not None:
            self._thread.join()
            self._thread = None

        if self._file is not None:
            self._file.flush()
            self._file.close()
            self._file = None
            self._writer = None

        self.recording = False

        return self.recording_dir

    def close(self):
        """Stop recording and release the LSL inlet."""

        self.stop()

        if self.inlet is not None:
            self.inlet.close_stream()
            self.inlet = None

    @property
    def error(self):
        return self._error
