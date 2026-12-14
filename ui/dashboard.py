from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout
)
from ui.analysis_panel import AnalysisPanel
from PyQt6.QtWidgets import QPushButton
class Dashboard(QWidget):

    def __init__(self,signal_buffer):
        super().__init__()
        self.analysis_panel = AnalysisPanel(
            signal_buffer
        )

        self.stream_status = QLabel(
            "EEG Stream: DISCONNECTED"
        )

        self.stream_name = QLabel(
            "Stream Name: ---"
        )

        self.channels = QLabel(
            "Channels: ---"
        )

        self.sample_rate = QLabel(
            "Sample Rate: ---"
        )

        self.samples_received = QLabel(
            "Samples Received: 0"
        )
        self.current_rate = QLabel(
            "Current Rate: ---"
        )
        self.recorder_status = QLabel(
    "Recorder: OFFLINE"
        )
        self.recording_indicator = QLabel("Recording: IDLE")
        self.recording_folder = QLabel("Recording Folder: ---")

        self.stimulus_status = QLabel(
            "Stimulus: OFFLINE"
        )

        self.controller_status = QLabel(
            "Controller: OFFLINE"
        )
        # buttons 
        self.start_session_btn = QPushButton(
            "START SESSION"
        )

        self.stop_session_btn = QPushButton(
            "STOP SESSION"
        )
        self.start_system_btn = QPushButton(
            "Start EEG Source"
        )

        self.stop_system_btn = QPushButton(
            "Stop EEG Source"
        )
        self.start_recorder_btn = QPushButton(
            "Start Recorder"
        )

        self.stop_recorder_btn = QPushButton(
            "Stop Recorder"
        )
        self.source_status = QLabel(
    "EEG Source: OFFLINE"
)

        layout = QVBoxLayout()

        layout.addWidget(self.stream_status)
        layout.addWidget(self.stream_name)
        layout.addWidget(self.channels)
        layout.addWidget(self.sample_rate)
        layout.addWidget(self.samples_received)
        layout.addWidget(
            self.recorder_status
        )
        layout.addWidget(self.recording_indicator)
        layout.addWidget(self.recording_folder)

        layout.addWidget(
            self.stimulus_status
        )

        layout.addWidget(
            self.controller_status
        )
        layout.addWidget(
                            self.current_rate
                        )
        # buttons 
        layout.addWidget(
           
            self.start_session_btn
        )
        layout.addWidget(
           
            self.stop_session_btn
        )

        layout.addWidget(
            self.start_system_btn
        )

        layout.addWidget(
            self.stop_system_btn
        )
        layout.addWidget(
            self.start_recorder_btn
        )

        layout.addWidget(
            self.stop_recorder_btn)
        layout.addWidget(self.analysis_panel)

    

    

        self.setLayout(layout)

    def set_connected(
        self,
        stream_name,
        channels,
        sample_rate
    ):
        self.stream_status.setText(
            "EEG Stream: CONNECTED"
        )

        self.stream_name.setText(
            f"Stream Name: {stream_name}"
        )

        self.channels.setText(
            f"Channels: {channels}"
        )

        self.sample_rate.setText(
            f"Sample Rate: {sample_rate}"
        )

    def set_disconnected(self):

        self.stream_status.setText(
            "EEG Stream: DISCONNECTED"
        )

        self.stream_name.setText(
            "Stream Name: ---"
        )

        self.channels.setText(
            "Channels: ---"
        )

        self.sample_rate.setText(
            "Sample Rate: ---"
        )
    def update_stats(
    self,
    samples_received,
    current_rate
                    ):

        self.samples_received.setText(
            f"Samples Received: {samples_received}"
        )

        self.current_rate.setText(
            f"Current Rate: {current_rate:.2f} Hz"
        )
    def update_service_status(
        self,
        recorder,
        stimulus,
        controller
    ):

        self.recorder_status.setText(
            f"Recorder: {recorder}"
        )

        self.stimulus_status.setText(
            f"Stimulus: {stimulus}"
        )

        self.controller_status.setText(
            f"Controller: {controller}"
        )
    def update_recording_status(self, recording):
        if recording:
            self.recording_indicator.setText(
                "Recording: ACTIVE"
            )
        else:
            self.recording_indicator.setText(
                "Recording: IDLE"
            )


    def update_recording_folder(self, folder):
        self.recording_folder.setText(
            f"Recording Folder: {folder}"
        )