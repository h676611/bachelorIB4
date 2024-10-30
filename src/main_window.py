import sys
import os
sys.path.append(os.getcwd())

from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from control_row import ControlRow
from julabo_row import JulaboRow


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("PSU Hub")
        self.resize(1000, 600)

        self.psus = {"LV": {"address": "ASRL5::INSTR", "port": 5555},
                     "HV": {"address": "USB0::0x05E6::0x2450::04424778::INSTR", "port": 5556},
                     "DMM": {"address": "USB0::0x05E6::0x6500::04543021::INSTR", "port": 5557}}
        self.julabo_port = "COM12"

        # Create a central widget and set it as the main window's central widget
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)

        # Create a vertical layout for the main window
        self.layout = QVBoxLayout(self.central_widget)

        self.process_rows = []

        for name, data  in self.psus.items():
            row = ControlRow(name, address=data["address"], port=data["port"])
            self.process_rows.append(row)
            self.layout.addWidget(row)

        self.julabo_row = JulaboRow(self.julabo_port)
        self.layout.addWidget(self.julabo_row)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec_())
