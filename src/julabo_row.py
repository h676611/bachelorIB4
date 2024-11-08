from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QLabel, QComboBox, QDoubleSpinBox,
    QLineEdit, QPushButton
)
from PyQt5.QtCore import Qt
import pyvisa
import serial.tools.list_ports

from led_widget import LedWidget  # Assuming led_widget.py has your LedWidget class
from julabo_remote.src.julabo import JULABO
from src.helpers import get_logger



class JulaboRow(QWidget):
    def __init__(self, port, led_size=15, parent=None):
        super().__init__(parent)

        self.led_size = led_size
        self.device_powered_on = False  # Track power state for toggle behavior
        self.port = port
        self.julabo = None
        self.logger = get_logger(f"Julabo control", log_level="INFO", verbose=True)
        self.font_size = 16

        # Main layout with header
        self.main_layout = QVBoxLayout(self)

        # Header label
        header_label = QLabel("Julabo Control")
        header_label.setStyleSheet("font-weight: bold; font-size: 25px;")
        self.main_layout.addWidget(header_label, alignment=Qt.AlignCenter)

        # Grid layout for aligned widgets
        self.row_layout = QGridLayout()

        # Dropdown for PyVISA address
        address_label = QLabel("PyVISA Address")
        address_label.setStyleSheet(f"font-size: {self.font_size}px;")
        self.device_combo = QComboBox(self)
        self.populate_device_list()
        if self.port not in [self.device_combo.itemText(i) for i in range(self.device_combo.count())]:
            self.device_combo.addItem(self.port)
        self.device_combo.setCurrentText(self.port)
        self.row_layout.addWidget(address_label, 1, 0)
        self.row_layout.addWidget(self.device_combo, 2, 0)

        # Spin box for temperature set point with two decimal precision
        temp_set_label = QLabel("Temperature Set Point")
        temp_set_label.setStyleSheet(f"font-size: {self.font_size}px;")
        self.temp_set_point = QDoubleSpinBox(self)
        self.temp_set_point.setDecimals(2)
        self.temp_set_point.setRange(-50.0, 150.0)
        self.temp_set_point.setValue(20.00)
        self.row_layout.addWidget(temp_set_label, 1, 1)
        self.row_layout.addWidget(self.temp_set_point, 2, 1)

        # Button for setting temperature
        self.set_temp_button = QPushButton("Set Temperature", self)
        self.set_temp_button.clicked.connect(self.set_temperature)
        self.row_layout.addWidget(self.set_temp_button, 2, 3)

        # Toggle power button
        self.power_button = QPushButton("Power On", self)
        self.power_button.setCheckable(True)
        self.power_button.clicked.connect(self.toggle_power)
        self.row_layout.addWidget(self.power_button, 2, 4)

        # Status LED as last item in the row
        status_label = QLabel("Status")
        status_label.setAlignment(Qt.AlignCenter)
        self.led = LedWidget(size=self.led_size)
        self.row_layout.addWidget(status_label, 1, 5)
        self.row_layout.addWidget(self.led, 2, 5)

        # Add row layout to main layout
        self.main_layout.addLayout(self.row_layout)

    def populate_device_list(self):
        """Populate the dropdown with available serial ports."""
        ports = serial.tools.list_ports.comports()
        self.device_combo.clear()
        if not ports:
            self.device_combo.addItem("No ports available")
        else:
            for port in ports:
                self.device_combo.addItem(port.device)

    def set_temperature(self):
        try:
            self.julabo.set_setpoint_temp(self.temp_set_point.value())
        except Exception as e:
            self.logger.info(f"An error occured when setting chiller setpoint: {e}")

    def toggle_power(self):
        if self.device_powered_on:
            self.power_off()
        else:
            self.power_on()

    def power_on(self):
        if not self.julabo:
            self.julabo = JULABO(self.device_combo.currentText(), verbose=True)
        try:
            self.julabo.set_power(1)
        except Exception as e:
            self.logger.info(f"An error occured when turning on chiller: {e}")
        status = self.julabo.get_status()
        if status:
            self.device_powered_on = True
            self.led.on()
            self.power_button.setText("Power Off")
        else:
            self.logger.warning(f"Handshake with chiller failed")

    def power_off(self):
        try:
            self.julabo.set_power(0)
        except Exception as e:
            self.logger.info(f"An error occured when turning off chiller: {e}")
        self.device_powered_on = False
        self.led.off()
        self.power_button.setText("Power On")
        self.logger.info("Powered off the Julabo device")
