# led_widget.py

from PyQt5.QtWidgets import QWidget, QHBoxLayout
from QLed import QLed


class LedWidget(QWidget):
    """TODO"""
    def __init__(self, parent=None, size=10):
        super().__init__(parent)

        # Set up the layout
        layout = QHBoxLayout(self)  # Use horizontal layout for the LED
        self._led = QLed(self, onColour=QLed.Green, offColour=QLed.Red, shape=QLed.Circle)
        self._led.value = False  # Set LED to red (off) by default
        self._led.setFixedSize(size, size)

        layout.addWidget(self._led)

    def toggle(self):
        """Toggle the LED state."""
        self._led.value = not self._led.value  # Toggle LED state
        self._led.onColour = QLed.Green if self._led.value else QLed.Red  # Set color based on state

    def on(self):
        """Turn the LED ON (green)."""
        self._led.value = True  # Set LED to ON

    def off(self):
        """Turn the LED OFF (red)."""
        self._led.value = False  # Set LED to OFF
