from PyQt6.QtWidgets import QApplication
from pylsl import StreamInfo

import os
import sys

if "CONDA_PREFIX" in os.environ:

    qt_plugins = os.path.join(
        os.environ["CONDA_PREFIX"],
        "Library",
        "lib",
        "qt6",
        "plugins"
    )
    

    os.environ["QT_PLUGIN_PATH"] = qt_plugins

    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = os.path.join(
        qt_plugins,
        "platforms"
    )
print("working")