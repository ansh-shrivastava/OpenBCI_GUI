from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow
)
from services.recorder import EEGRecorder
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import QTimer
from services.recorder import EEGRecorder
from pylsl import resolve_byprop
from ui.dashboard import Dashboard
from monitoring.process_manager import ProcessManager
import time
import numpy as np
from pylsl import (
    resolve_byprop,
    StreamInlet
)
import sys
from analysis.signal_buffer import SignalBuffer

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "EEG Acquisition Suite"
        )

        self.resize(
            600,
            300
        )
        self.service_timer = QTimer()

        self.service_timer.timeout.connect(
            self.update_service_status
        )

        self.service_timer.start(1000)
        self.signal_buffer = SignalBuffer(
    channels=16,
    sample_rate=125,
    seconds=10
)

        self.dashboard = Dashboard(self.signal_buffer)

#         print(
#     "MAIN BUFFER ID:",
#     id(self.signal_buffer)
# )

        
        self.dashboard.update_service_status(
    "OFFLINE",
    "OFFLINE",
    "OFFLINE"
)

        self.setCentralWidget(
            self.dashboard
        )
        self.monitor_timer = QTimer()

        self.monitor_timer.timeout.connect(
            self.check_eeg_stream
        )

        self.monitor_timer.start(1000)
        self.eeg_inlet = None
#         self.signal_buffer = SignalBuffer(
#     channels=16,
#     sample_rate=125,
#     seconds=10
# )

        self.samples_received = 0

        self.last_rate_time = time.time()

        self.last_sample_count = 0
        self.process_manager = ProcessManager()
        self.recorder = EEGRecorder()
        self.eeg_stream_info = None

        self.dashboard.update_recording_status(False)
        #button connections 
        self.dashboard.start_system_btn.clicked.connect(
            self.start_eeg_source
        )

        self.dashboard.stop_system_btn.clicked.connect(
            self.stop_eeg_source
        )
        self.dashboard.start_recorder_btn.clicked.connect(
        self.start_recorder
    )

        self.dashboard.stop_recorder_btn.clicked.connect(
        self.stop_recorder
        )
        self.dashboard.start_session_btn.clicked.connect(
        self.start_session
    )

        self.dashboard.stop_session_btn.clicked.connect(
            self.stop_session
        )

    def check_eeg_stream(self):

        try:

            streams = resolve_byprop(
                'name',
                'obci_eeg1',
                timeout=0.5
            )

            if len(streams) > 0:
                self.eeg_stream_info = streams[0]

                stream = streams[0]

                if self.eeg_inlet is None:

                    self.eeg_inlet = StreamInlet(
                        stream
                    )

                    print(
                        "EEG inlet created"
                    )
                self.read_eeg_data()

                self.dashboard.set_connected(
                    stream.name(),
                    stream.channel_count(),
                    stream.nominal_srate()
                )
                if self.process_manager.is_running(
                    "synthetic"
                ):

                    self.dashboard.update_service_status(

                        "N/A",

                        "N/A",

                        "N/A"
                    )

            else:
                self.eeg_stream_info = None
                self.samples_received = 0
                self.eeg_inlet = None
                self.dashboard.set_disconnected()
            
        
                

        except Exception as e:

            print(
                "Stream Error:",
                e
            )
            self.eeg_inlet = None

            self.samples_received = 0

            self.dashboard.set_disconnected()
    def update_service_status(self):

        recorder_status = (
            self.process_manager.get_status(
                "recorder"
            )
        )

        stimulus_status = (
            self.process_manager.get_status(
                "stimulus"
            )
        )

        controller_status = (
            self.process_manager.get_status(
                "controller"
            )
        )
        source_status = (
    self.process_manager.get_status(
        "synthetic"
    )
)

        self.dashboard.update_service_status(

            recorder_status,

            stimulus_status,

            controller_status
        )
    
    def read_eeg_data(self):

        if self.eeg_inlet is None:
            return

        try:

            samples, timestamps = self.eeg_inlet.pull_chunk(
                timeout=0.0,
                max_samples=256
            )

            count = len(timestamps)

            if count > 0:
                # print(
                #     "Incoming shape:",
                #     np.asarray(samples).shape,
                #     "| Buffer channels:",
                #     self.signal_buffer.channels
                # )

                # Feed visualization buffer
                self.signal_buffer.add_samples(
                    samples,
                    timestamps
                )
#                 print(
#     "ACQUISITION:",
#     id(self.signal_buffer),
#     self.signal_buffer.get_data().shape
# )

                # print(
                #     "PANEL:",
                #     id(self.dashboard.analysis_panel.signal_buffer),
                #     self.dashboard.analysis_panel.signal_buffer.get_data().shape
                # )

#                 print(
#     "MAIN BUFFER CONTENT:",
#     self.signal_buffer.get_data().shape
# )
#                 print(
#     "Buffer shape after:",
#     self.signal_buffer.get_data().shape
#)
                

                self.samples_received += count

                # Debug output
                print(
                    f"Received: {count} | "
                    f"Buffer: {len(self.signal_buffer.get_data())}"
                )

            now = time.time()

            elapsed = now - self.last_rate_time

            if elapsed >= 1.0:

                new_samples = (
                    self.samples_received -
                    self.last_sample_count
                )

                current_rate = new_samples / elapsed

                self.dashboard.update_stats(
                    self.samples_received,
                    current_rate
                )

                self.last_rate_time = now
                self.last_sample_count = self.samples_received

        except Exception as e:

            print("Read Error:", e)

    # def read_eeg_data(self):

    #     if self.eeg_inlet is None:
    #         return

    #     try:

    #         samples, timestamps = self.eeg_inlet.pull_chunk(
    #                 timeout=0.0,
    #                 max_samples=256
    #             )
    #         if timestamps: self.signal_buffer.add_samples(
    #                                 samples,
    #                                 timestamps)    
           
            

    #         count = len(timestamps)

    #         self.samples_received += count

    #         now = time.time()

    #         elapsed = (
    #             now -
    #             self.last_rate_time
    #         )

    #         if elapsed >= 1.0:

    #             new_samples = (
    #                 self.samples_received
    #                 -
    #                 self.last_sample_count
    #             )

    #             current_rate = (
    #                 new_samples /
    #                 elapsed
    #             )

    #             self.dashboard.update_stats(
    #                 self.samples_received,
    #                 current_rate
    #             )

    #             self.last_rate_time = now

    #             self.last_sample_count = (
    #                 self.samples_received
    #             )

    #     except Exception as e:

    #         print(
    #             "Read Error:",
    #             e
    #         )
            # sub process killer 
    def closeEvent(self, event):
        try:
            self.recorder.close()
        except Exception as exc:
            print(f"[Recorder] Shutdown error: {exc}")

        self.process_manager.stop_all()
        event.accept()
        # data start stop 
    def start_eeg_source(self):

        self.process_manager.start_process(

            "synthetic",

            "services/synthetic_eeg.py"
        )

    def stop_eeg_source(self):

        self.process_manager.stop_process(
            "synthetic"
        )
    def start_recorder(self):
        if self.recorder.recording:
            return

        if self.eeg_stream_info is None:
            QMessageBox.warning(
                self,
                "EEG Stream Unavailable",
                "Connect an EEG stream before starting recording."
            )
            return

        try:
            folder = self.recorder.start(
                stream_info=self.eeg_stream_info
            )

            self.dashboard.update_recording_status(True)
            self.dashboard.update_recording_folder(str(folder))

            print(f"[Recorder] Recording started: {folder}")

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Recording Error",
                str(exc)
            )


    def stop_recorder(self):
        if not self.recorder.recording and self.recorder._thread is None:
            return

        try:
            folder = self.recorder.stop()

            self.dashboard.update_recording_status(False)

            if folder:
                self.dashboard.update_recording_folder(str(folder))

            print(f"[Recorder] Recording stopped: {folder}")

            if self.recorder.error:
                QMessageBox.warning(
                    self,
                    "Recorder Error",
                    self.recorder.error
                )

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Recording Error",
                str(exc)
            )
    def start_session(self):

        print(
            "Starting session..."
        )
    def stop_session(self):

        print(
            "Stopping session..."
        )
        


def run():

    app = QApplication(
        sys.argv
    )

    window = MainWindow()

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    run()