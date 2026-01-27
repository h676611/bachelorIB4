import pyvisa

"""A very simple script for listing out pyvisa resources"""

rm = pyvisa.ResourceManager()
print("List of connected pyvisa resources")
print(rm.list_resources())
