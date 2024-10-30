import pyvisa
import time
import threading
import os
from PyQt5.QtWidgets import (QWidget,
                             QComboBox,
                             QSpinBox,
                             QPushButton,
                             QHBoxLayout,
                             QLabel,
                             QVBoxLayout,
                             QSpacerItem,
                             QSizePolicy,
                             QGridLayout)
from PyQt5.QtCore import Qt

from led_widget import LedWidget
from psu_remote.src.psu_hmp4040 import HMP4040
from psu_remote.src.psu_k2450 import K2450
from psu_remote.src.mm_k6500 import K6500
from influx_scripts.scripts.write_value import push_data
from src.helpers import get_logger

class ControlRow(QWidget):
    def __init__(self, name, address="test", port=5555, led_size=15, parent=None):
        super().__init__(parent)

        self.name = name
        self.led_size = led_size
        self.address = address
        self.port = port
        self.process_running = False
        self.logger = get_logger(f"{name} control row", log_level="INFO",
                                 verbose=True)

        #influx settings
        self.influx_logging = False
        self.influx_rate = 5 #delay between uploads
        self.url = "http://localhost:8086"
        self.org="UiB"
        self.measurement = "PCTM"
        self.bucket="qaqc_db"
        self.token = os.environ["INFLUX_TOKEN"]

        if self.name == "LV":
            self.psu = HMP4040(verbose=True)
        elif self.name == "HV":
            self.psu = K2450(verbose=True)
        elif self.name == "DMM":
            self.psu = K6500(verbose=True)
        else:
            raise ValueError(f"Unsipported name: {self.name}")

        # Main vertical layout for the row, including header
        self.main_layout = QVBoxLayout(self)

        # Header label
        header_label = QLabel(f"{self.name} Connection")
        header_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.main_layout.addWidget(header_label, alignment=Qt.AlignCenter)

        # Grid layout for aligned labels and widgets
        self.row_layout = QGridLayout()

        # Dropdown for PyVISA devices
        device_label = QLabel("PyVISA Address")
        self.device_combo = QComboBox(self)
        self.populate_device_list()
        if self.address not in [self.device_combo.itemText(i) for i in range(self.device_combo.count())]:
            self.device_combo.addItem(self.address)
        self.device_combo.setCurrentText(self.address)
        self.row_layout.addWidget(device_label, 1, 0)
        self.row_layout.addWidget(self.device_combo, 2, 0)

        # Spin box for port
        spin_label = QLabel("Port")
        self.spin_box = QSpinBox(self)
        self.spin_box.setRange(0, 9999)
        self.spin_box.setValue(self.port)
        self.row_layout.addWidget(spin_label, 1, 1)
        self.row_layout.addWidget(self.spin_box, 2, 1)

        # Toggle start/stop button
        self.start_button = QPushButton("Start", self)
        self.start_button.setCheckable(True)
        self.start_button.clicked.connect(self.toggle_process)
        self.row_layout.addWidget(self.start_button, 2, 2)

        # Conditional "Log to Influx" button for rows containing "HV" or "LV"
        if "HV" in self.name or "LV" in self.name:
            self.log_button = QPushButton("Log to Influx", self)
            self.log_button.setCheckable(True)
            self.log_button.clicked.connect(self.toggle_log)
            self.row_layout.addWidget(self.log_button, 2, 3)
        else:
            # Spacer item for alignment
            spacer = QSpacerItem(200, 20, QSizePolicy.Preferred,
                                 QSizePolicy.Minimum)
            self.row_layout.addItem(spacer, 2, 3)

        # Status LED as the last component
        status_label = QLabel("Status")
        status_label.setAlignment(Qt.AlignCenter)
        self.led = LedWidget(size=self.led_size)
        self.row_layout.addWidget(status_label, 1, 4)
        self.row_layout.addWidget(self.led, 2, 4)

        # Add the row layout to the main layout
        self.main_layout.addLayout(self.row_layout)

    def populate_device_list(self):
        rm = pyvisa.ResourceManager()
        devices = rm.list_resources()  # List all connected PyVISA devices
        self.device_combo.addItems(devices)

    def toggle_process(self):
        self.logger.debug("toggle process button pressed")
        if self.process_running:
            self.stop()
        else:
            self.start()

    def toggle_log(self):
        self.logger.debug("toggle log button pressed")
        if self.influx_logging:
            self.stop_logging()
        else:
            self.start_logging()

    def start(self):
        try:
            self.psu.connect_psu("pyvisa", address=self.device_combo.currentText())
            self.psu.start_queue(port=self.spin_box.value())
        except Exception as e:
            self.logger.info(f"Error connecting to {self.name} PSU")
            return
        _id = self.psu.get_id()
        if _id:
            self.process_running = True
            self.led.on()
            self.start_button.setChecked(True)
            self.start_button.setText("Stop")
            self.logger.info(f"{self.name} communication established")
        else:
            self.logger.warning(f"Handshake failed with {self.name} PSU")

    def stop(self):
        self.psu.stop_queue()
        self.process_running = False
        self.start_button.setChecked(False)
        self.start_button.setText("Stop")
        self.led.off()

    def start_logging(self):
        self.influx_logging = True
        self.logging_thread = threading.Thread(target=self.log_data)
        self.logging_thread.start()
        self.log_button.setChecked(True)
        self.log_button.setText("Stop logging")
        self.logger.info(f"Logging to Influx started for {self.name} PSU")

    def stop_logging(self):
        self.influx_logging = False
        if self.logging_thread:
            self.logging_thread.join()
            self.logging_thread = None
        self.log_button.setChecked(False)
        self.log_button.setText("Log to Influx")
        self.logger.info(f"Logging to Influx stopped for {self.name} PSU")

    def log_data(self):
        prev = time.time()
        while self.influx_logging and self.process_running:
            now = time.time()
            if now - prev > self.influx_rate:
                for i,db in enumerate(["", "_2"]):
                    if "LV" in self.name:
                        channel = 1 if i==0 else 3
                        self.psu.set_channel(channel)
                    voltage = self.psu.get_voltage()
                    current = self.psu.get_current()
                    push_data(f"{self.bucket}{db}", self.measurement, f"{self.name}_voltage",voltage, self.token, self.url, self.org)
                    push_data(f"{self.bucket}{db}", self.measurement, f"{self.name}_current", current, self.token, self.url, self.org)

                prev = now
