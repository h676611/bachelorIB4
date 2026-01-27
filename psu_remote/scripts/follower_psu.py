import sys, os
sys.path.append(os.getcwd())
from src.psu_k2450 import K2450

"""A simple script to test the remote controll capabilities of the module"""

#this psu communicates with another PSU class instance through port 5556 using ZeroMQ
#start leader_psu.py in another process for this PSU to have something to connect to
psu = K2450(verbose=True)
psu.connect_psu("zmq", 5556)

#psu.set_channel(1)
#psu.set_voltage(10)
#print(psu.get_voltage())
print(psu.get_id())

