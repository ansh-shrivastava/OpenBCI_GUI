
import numpy as np
import pyqtgraph as pg

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QSpinBox
)
from PyQt6.QtCore import QTimer
class AnalysisPanel(QWidget):

    def __init__(self, signal_buffer, parent=None):
        super().__init__(parent)

        self.signal_buffer = signal_buffer
        self.sample_rate = signal_buffer.sample_rate

        # Header
        header = QHBoxLayout()

        title = QLabel("EEG VISUAL ANALYSIS")
        title.setStyleSheet(
            "font-size: 16px; font-weight: bold;"
        )

        self.mode_selector = QComboBox()
        self.mode_selector.addItems([
            "Raw EEG",
            "Multichannel EEG",
            "FFT Spectrum",
            "Power Spectral Density"
        ])

        self.channel_selector = QSpinBox()
        self.channel_selector.setRange(
            1, signal_buffer.channels
        )
        self.channel_selector.setPrefix("CH ")

        header.addWidget(title)
        header.addStretch()
        header.addWidget(QLabel("Visualization:"))
        header.addWidget(self.mode_selector)
        header.addWidget(self.channel_selector)

        # Plot
        self.plot = pg.PlotWidget()
        self.plot.setBackground("#151922")
        self.plot.showGrid(x=True, y=True, alpha=0.2)

        self.plot.setLabel("left", "Amplitude")
        self.plot.setLabel("bottom", "Time", units="s")

        # Persistent curve
        self.curve = self.plot.plot(
            pen=pg.mkPen("#22B8A5", width=1.5)
        )

        layout = QVBoxLayout()
        layout.addLayout(header)
        layout.addWidget(self.plot)

        self.setLayout(layout)

        self.mode_selector.currentTextChanged.connect(
            self.update_visualization
        )

        self.channel_selector.valueChanged.connect(
            self.update_visualization
        )

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(
            self.update_visualization
        )
        self.refresh_timer.start(150)

    def update_visualization(self, *args):
        print(
    "PANEL BUFFER ID:",
    id(self.signal_buffer)
)

        print(
            "PANEL BUFFER CONTENT:",
            self.signal_buffer.get_data().shape
        )

        data = self.signal_buffer.get_data()

        print(
    "PLOT DEBUG:",
    type(data),
    getattr(data, "shape", None),
    "size:",
    getattr(data, "size", None)
)

        if len(data) < 2:
            return

        mode = self.mode_selector.currentText()
        channel = self.channel_selector.value() - 1

        if mode == "Raw EEG":

            signal = data[:, channel]
            signal = signal - np.mean(signal)

            time_axis = (
                np.arange(len(signal)) / self.sample_rate
            )
            print(
    "CURVE DEBUG:",
    len(time_axis),
    len(signal),
    np.min(signal),
    np.max(signal)
)

            self.curve.setData(time_axis, signal)

            self.plot.setLabel(
                "bottom", "Time", units="s"
            )
            self.plot.setLabel(
                "left", "Amplitude (a.u.)"
            )

            self.plot.setTitle(
                f"Raw EEG - CH{channel + 1}"
            )

            self.plot.setXRange(
                0, len(signal) / self.sample_rate,
                padding=0
            )

            amplitude = max(
                np.max(np.abs(signal)), 1e-6
            )

            self.plot.setYRange(
                -amplitude * 1.2,
                amplitude * 1.2,
                padding=0
            )

        elif mode == "Multichannel EEG":

            time_axis = (
                np.arange(len(data)) / self.sample_rate
            )

            # Use a separate PlotDataItem per channel
            self.plot.clear()

            for ch in range(data.shape[1]):

                signal = data[:, ch]
                signal = signal - np.mean(signal)

                scale = max(np.std(signal), 1e-6)
                signal = signal / scale

                self.plot.plot(
                    time_axis,
                    signal + ch * 5,
                    pen=pg.mkPen(
                        pg.intColor(ch, hues=data.shape[1])
                    )
                )

            self.plot.setLabel(
                "bottom", "Time", units="s"
            )
            self.plot.setLabel(
                "left", "Channel Offset"
            )
            self.plot.setTitle("Multichannel EEG")

        elif mode == "FFT Spectrum":

            signal = data[:, channel]
            signal = signal - np.mean(signal)

            window = np.hanning(len(signal))

            spectrum = np.abs(
                np.fft.rfft(signal * window)
            )

            frequencies = np.fft.rfftfreq(
                len(signal),
                d=1 / self.sample_rate
            )

            self.curve.setData(
                frequencies, spectrum
            )

            self.plot.setLabel(
                "bottom", "Frequency", units="Hz"
            )
            self.plot.setLabel(
                "left", "FFT Magnitude"
            )
            self.plot.setTitle(
                f"FFT - CH{channel + 1}"
            )

            self.plot.setXRange(
                0, self.sample_rate / 2,
                padding=0
            )

        elif mode == "Power Spectral Density":

            signal = data[:, channel]
            signal = signal - np.mean(signal)

            window = np.hanning(len(signal))

            spectrum = np.abs(
                np.fft.rfft(signal * window)
            ) ** 2

            psd = spectrum / (
                self.sample_rate * np.sum(window ** 2)
            )

            frequencies = np.fft.rfftfreq(
                len(signal),
                d=1 / self.sample_rate
            )

            self.curve.setData(
                frequencies, psd
            )

            self.plot.setLabel(
                "bottom", "Frequency", units="Hz"
            )
            self.plot.setLabel(
                "left", "Power Spectral Density"
            )
            self.plot.setTitle(
                f"PSD - CH{channel + 1}"
            )

            self.plot.setXRange(
                0, self.sample_rate / 2,
                padding=0
            )



