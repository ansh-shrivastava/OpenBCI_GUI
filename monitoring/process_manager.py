import subprocess
import sys


class ProcessManager:

    def __init__(self):

        self.processes = {}

    def start_process(
    self,
    name,
    script_path,
    args=None
            ):

        if name in self.processes:

            process = self.processes[name]

            if process.poll() is None:
                return

        command = [
            sys.executable,
            script_path
        ]

        if args:

            command.extend(args)

        process = subprocess.Popen(
            command
        )

        self.processes[name] = process

    def stop_process(
        self,
        name
    ):

        if name not in self.processes:
            return

        process = self.processes[name]

        if process.poll() is None:

            process.terminate()

    def is_running(
        self,
        name
    ):

        if name not in self.processes:
            return False

        process = self.processes[name]

        return process.poll() is None
    def get_status(self, name):

        if name not in self.processes:
            return "OFFLINE"

        process = self.processes[name]

        if process.poll() is None:
            return "RUNNING"

        return "STOPPED"
    def stop_all(self):

        for process in self.processes.values():

            if process.poll() is None:

                process.terminate()