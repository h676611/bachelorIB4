#standard and third party python libraries
import json
import pickle
import pyvisa
import re
import sys
from threading import Thread
import time
import zmq

#local modules
from .psu_messager import PSUMessager
from .dummy_psu import DummyPSU
from .helpers import check_port, get_logger


class PSU():
    """General class for remote controlling a PSU unit.

    This is a generic class. To setup use for a specific brand of PSU.
    I recommend creating a mixin class inheriting from this class.
    """

    def __init__(self, channels=4, current_unit="A",
                 voltage_unit="V", verbose=False, log_level="INFO"):
        self.psu = None
        self.verbose = verbose
        self.log_level = log_level
        self.logger = get_logger(__name__, log_level=log_level,verbose=verbose)
        self.channels = channels
        self.current_unit = current_unit
        self.voltage_unit = voltage_unit
        self.prefixes = {"":1, "m":1E-3, "mu":1E-6, "n":1E-9}
        self.current_unit_mult = self._set_unit_mult(self.current_unit, "A")
        self.voltage_unit_mult = self._set_unit_mult(self.voltage_unit, "V")
        self.thread = None
        self.timeout = 3000  # ms
        self.write_termination = "\n"
        self.read_termination = "\n"

        #NB: Define appropriate commands in specific PSU mixins.
        #See for example the HMP4040 mixin class.
        #Values below will work with the DummyPSU class
        self.visa_commands = {
            #"reset": "RESET CMD",
            "get_id": "GET ID CMD",
            "set_channel": "SET CHANNEL:",
            "get_channel": "GET CHANNEL",
            "set_output": "SET CHANNEL OUTPUT:",
            "set_output_all": "SET ALL OUTPUT:",
            #"get_error": "GET ERROR CMD",
            #"set_source": "SET SOURCE CMD",
            #"set_autorange": "SET AUTORANGE CMD",
            "set_current": "SET CURRENT:",
            "set_voltage": "SET VOLTAGE:",
            "get_current": "GET CURRENT",
            "get_voltage": "GET VOLTAGE",
            #"set_current_voltage": SET VOLTAGE CURRENT,
            #"set_current_limit": "SET CURRENT LIMIT CMD",
            #"set_voltage_limit": "SET VOLTAGE LIMIT CMD",
            #"get_display_current": "GET DISPLAY CURRENT CMD",
            #"get_display_voltage": "GET DISPLAY VOLTAGE CMD",
            #"get_display_output": "GET DISPLAY OUTPUT CMD",
            #"get_current_limit": "GET CURRENT LIMIT CMD",
            #"get_voltage_limit": "GET VOLTAGE LIMIT CMD",
            #"set_remote": {"mixed": "MIXED MODE CMD", "local":
            #               "LOCAL MODE CMD", "remote": "REMOTE MODE CMD"}
            #"set_four_wire_sense": SET FOUR WIRE SENSE CMD
            }

    def _set_unit_mult(self, unit, aorv):
        allowed = [prefix+aorv for prefix in self.prefixes]
        if unit not in allowed:
            raise ValueError("unit {} not supported. Please select one of {}"
                             .format(unit,allowed))
        return self.prefixes[unit.strip(aorv)]

    def connect_psu(self, mode, address=None, port="5556", remote_ip=None):
        """Connect to power supply unit."""

        if mode == "dummy":
            self.psu = DummyPSU(verbose=self.verbose, log_level=self.log_level)
            self.psu.connect()
            self.logger.info("Connected to dummy PSU")
        elif mode == "pyvisa":
            if not address:
                raise ValueError("Missing pyvisa address")
            self.psu = pyvisa.ResourceManager().open_resource(address)
            self.logger.info("Connected to pyvisa resource {}".format(address))
            self.psu.write_termination = self.write_termination
            self.psu.read_termination  = self.read_termination
            self.psu.timeout = self.timeout
        elif mode == "zmq":
            self.psu = PSUMessager(port, remote_ip=remote_ip,
                                   verbose=self.verbose,
                                   log_level=self.log_level)
            self.psu.connect()
            self.logger.info("Connected to PSU using ZMQ through port {}"
                              .format(port))
        else:
            e = "{mode} is not a valid mode of connection to the PSU"
            self.logger.error(e)
            raise ValueError(e)

    def _write_message(self, message):
        """Send a 'write' message to PSU."""
        self.logger.info("Writing message to PSU: " + str(message))
        self.psu.write(message)
        return message

    def _query_message(self, message):
        """Send a 'query' message to PSU."""
        self.logger.info("Querying PSU: " + str(message))
        response = self.psu.query(message)
        self.logger.info("PSU response: " + str(response).rstrip("\n"))
        return response

    def safe_exit(self):
        """Turn off PSU output and terminate program."""
        self.ramp_down()
        self.set_output(False)
        self.logger.info("PSU output is OFF. Terminating")
        sys.exit(0)

    def generic_message(self, type, body):
        """Send a generic message to the PSU"""
        if type == "write":
            return self._write_message(body)
        elif type == "query":
            return self._query_message(body)
        else:
            raise ValueError("{type} is not a valid message type")

    def _queue(self, port):
        """Set up zmq message queue"""
        context = zmq.Context()
        socket = context.socket(zmq.REP)
        socket.bind("tcp://*:{}".format(port))
        self.logger.info("Message queue binding to port {}".format(port))

        while True:
            message = pickle.loads(socket.recv())
            self.logger.info("Message queue received request: "
                              + json.dumps(message))
            response = self.generic_message(message["type"], message["body"])
            self.logger.info("Message queue sending response: "
                              + json.dumps(response))
            socket.send(pickle.dumps(response))

    def start_queue(self, port):
        """Start a zmq message queue through port [port]
        Any commands received through this port is forwarded to the PSU
        """
        port = check_port(port)
        self.thread = Thread(target = self._queue, args=(port,), daemon=True)
        self.thread.start()
        self.logger.info(f"started zmq message queue at port {port}")

    def stop_queue(self):
        """ Stop the zmq message queue if it is running """
        if self.thread:
            self.logger.info("Stopping message queue")
            self.thread.join()
        else:
            self.info("tried to stop queue but no queue was running")

    def close(self):
        """Sever connection to the psu"""
        raise NotImplementedError

    def turn_off(self):
        "Set PSU voltage to zero and turn off outout"
        self.set_voltage(0)
        self.set_output(False)

    def ramp_down(self, steps=5, wait=0.5):
        """Ramp down voltage in steps and turn off output
        ramping is done in steps of [step] with a wait time of [wait]
        between each step
        """
        #TODO: for all channels?
        self.logger.info("Ramping down voltage and disabling output")
        voltage_now = int(self.get_display_voltage())
        voltages = [int(voltage_now - i*voltage_now/float(steps))
                    for i in range(steps+1)]
        for voltage in voltages:
            self.set_voltage(voltage)
            time.sleep(wait)
        self.set_output(False)

    def _check_boolean(self, value):
        """Validate boolean and return string '0' or '1'"""
        if type(value) == bool:
            value = str(int(value))
        elif type(value) == int:
            if value not in [0,1]:
                raise ValueError("input argument must be a boolean value;"
                                 + " 0 or 1; or '0' or '1'")
            value = str(value)
        elif type(value) == str:
            if value.lower() in ["true", "false"]:
                map = {"true": "1", "false": "0"}
                value = map[value.lower()]
            if value not in ["0","1"]:
                raise ValueError("input argument must be a boolean value")
        return value

    def _check_channel(self, channel):
        if (channel not in range(1, self.channels + 1)
            or int(channel) not in range(1, self.channels + 1)):
            raise ValueError("Channel invalid or outside of instrument range")
        return str(channel)

    def set_channel(self, channel):
        """Select output channel"""
        if not self.visa_commands["set_channel"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        return self._write_message(self.visa_commands["set_channel"] + channel)

    def set_output_all(self, enable):
        """Turn on all active channels. True to enable, False to disable."""
        if not self.visa_commands["set_output_all"]:
                raise NotImplementedError
        enable = self._check_boolean(enable)
        return self._write_message(
            self.visa_commands["set_output_all"] + enable)

    def set_output(self, enable):
        """Activate the current channel for output"""
        if not self.visa_commands["set_output"]:
            raise NotImplementedError
        enable = self._check_boolean(enable)
        return self._write_message(self.visa_commands["set_output"] + enable)

    def set_source(self, source):
        """Set output to current or voltage."""
        if not self.visa_commands["set_source"]:
            raise NotImplementedError
        if type(source) is not str:
            raise ValueError("source must be a string")
        source.upper()
        if source not in ["VOLT", "CURR"]:
            raise ValueError("source must be VOLT or CURR")
        return self._write_message(self.visa_commands["set_source"] + source)

    def set_autorange(self, enable):
        """Turn autorange on or off."""
        if not self.visa_commands["set_autorange"]:
            raise NotImplementedError
        enable = self._check_boolean(enable)
        return self._write_message(self.visa_commands["set_autorange"] + enable)

    def get_error(self):
        """Queries the event queue of the oldest error
         and removes it from the queue"""
        if not self.visa_commands["get_error"]:
            raise NotImplementedError
        return self._query_message(self.visa_commands["get_error"])

    def get_channel(self):
        """query channel"""
        if not self.visa_commands["get_channel"]:
            raise NotImplementedError
        return self._query_message(self.visa_commands["get_channel"])

    def get_id(self):
        """query instrument identification"""
        if not self.visa_commands["get_id"]:
            raise NotImplementedError
        return self._query_message(self.visa_commands["get_id"])

    def reset(self):
        """reset instrument"""
        if not self.visa_commands["reset"]:
            raise NotImplementedError
        return self._write_message(self.visa_commands["reset"])

    def set_current(self, current):
        """Set source current."""
        if not self.visa_commands["set_current"]:
            raise NotImplementedError
        current = str(current * self.current_unit_mult)
        return self._write_message(self.visa_commands["set_current"] + current)

    def set_voltage(self, voltage):
        """Set source voltage."""
        if not self.visa_commands["set_voltage"]:
            raise NotImplementedError
        voltage = str(voltage * self.voltage_unit_mult)
        return self._write_message(self.visa_commands["set_voltage"] + voltage)

    def set_voltage_range(self, range):
        """Set the source voltage range"""
        if not self.visa_commands["set_voltage_range"]:
            raise NotImplementedError
        return self._write_message(self.visa_commands["set_voltage_range"] + range)

    def set_current_voltage(self, current, voltage):
        """Set current and voltage in the same command"""
        if not self.visa_commands["set_current_voltage"]:
            raise NotImplementedError
        current = str(current * self.current_unit_mult)
        voltage = str(voltage * self.voltage_unit_mult)
        return_message = self._write_message(
            self.visa_commands["set_current_voltage"].format(current=current,
                                                             voltage=voltage))

    def set_channel_current_voltage(self, channel, current, voltage):
        """Set current and voltage in the same command"""
        if not self.visa_commands["set_channel_current_voltage"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        current = str(current * self.current_unit_mult)
        voltage = str(voltage * self.voltage_unit_mult)
        return_message = (self._write_message(
            self.visa_commands["set_channel_current_voltage"]
            .format(channel=channel, current=current, voltage=voltage)))

    def get_current(self):
        """Measure the current."""
        if not self.visa_commands["get_current"]:
            raise NotImplementedError
        return (float(self._query_message(self.visa_commands["get_current"]))
                /self.current_unit_mult)

    def get_voltage(self):
        """Measure the voltage."""
        if not self.visa_commands["get_voltage"]:
            raise NotImplementedError
        return (float(self._query_message(self.visa_commands["get_voltage"]))
                /self.voltage_unit_mult)

    def set_current_limit(self, current):
        """Set current limit when output is voltage."""
        if not self.visa_commands["set_current_limit"]:
            raise NotImplementedError
        current = str(current * self.current_unit_mult)
        return self._write_message(
            self.visa_commands["set_current_limit"] + current)

    def set_voltage_limit(self, voltage):
        """ Set voltage limit when output is current."""
        if not self.visa_commands["set_voltage_limit"]:
            raise NotImplementedError
        voltage = str(voltage * self.voltage_unit_mult)
        return self._write_message(
            self.visa_commands["set_voltage_limit"] + voltage)

    def get_display_current(self):
        """Query display current """
        if not self.visa_commands["get_display_current"]:
            raise NotImplementedError
        return (float(self._query_message(
            self.visa_commands["get_display_current"]))/self.current_unit_mult)

    def get_display_voltage(self):
        """Query display voltage"""
        if not self.visa_commands["get_display_voltage"]:
            raise NotImplementedError
        return (float(self._query_message(
            self.visa_commands["get_display_voltage"]))/self.voltage_unit_mult)

    def get_channel_display_current(self, channel):
        """Query display current at specific channel"""
        if not self.visa_commands["get_channel_display_current"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        return (float(self._query_message(
            self.visa_commands["get_channel_display_current"].format(channel=channel)))/self.current_unit_mult)

    def get_channel_display_voltage(self, channel):
        """Query display voltage at specific channel"""
        if not self.visa_commands["get_channel_display_voltage"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        return (float(self._query_message(
            self.visa_commands["get_channel_display_voltage"].format(channel=channel)))/self.voltage_unit_mult)

    def get_display_output(self):
        """Query main output """
        #TODO convert units
        if not self.visa_commands["get_display_output"]:
            raise NotImplementedError
        return self._query_message(self.visa_commands["get_display_output"])

    def get_current_limit(self):
        """Query current limit limit"""
        if not self.visa_commands["get_current_limit"]:
            raise NotImplementedError
        return (float(self._query_message(
            self.visa_commands["get_current_limit"]))/self.current_unit_mult)

    def get_voltage_limit(self):
        """Query voltage limit limit"""
        if not self.visa_commands["get_voltage_limit"]:
            raise NotImplementedError
        return (float(self._query_message(
            self.visa_commands["get_voltage_limit"]))/self.voltage_unit_mult)

    def set_remote(self, mode):
        """Set local, remote or mixed mode of operation for the PSU"""
        if not self.visa_commands["set_remote"]:
            raise NotImplementedError
        if mode not in self.visa_commands["set_remote"].keys():
            raise ValueError("Invalid remote mode")
        return self._query_message(
            self.visa_commands["get_voltage_limit"][mode])

    def set_four_wire_sense(self, enable):
        """Set four wire sense mode"""
        if not self.visa_commands["set_four_wire_sense"]:
            raise NotImplementedError
        enable = self._check_boolean(enable)
        return self._write_message(
            self.visa_commands["set_four_wire_sense"] + enable)

    def get_channel_voltage(self, channel):
        """ read voltage at specific channel """
        if not self.visa_commands["get_channel_voltage"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        cmd = (self.visa_commands["get_channel_voltage"].format(channel=channel))
        response = self._query_message(cmd)
        try:
            return float(response.strip())
        except Exception:
            self.logger.warning(f"Could not parse voltage from '{response}'")
            return response

    def set_channel_voltage(self, channel, voltage):
        """Set source voltage at specific channel"""
        if not self.visa_commands["set_channel_voltage"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        voltage = str(voltage * self.voltage_unit_mult)
        return self._write_message(
            self.visa_commands["set_channel_voltage"].format(channel=channel, voltage=voltage))

    def get_channel_current(self, channel):
        """ read current at specific channel """
        if not self.visa_commands["get_channel_current"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        cmd = (self.visa_commands["get_channel_current"].format(channel=channel))
        response = self._query_message(cmd)
        try:
            return float(response.strip())
        except Exception:
            self.logger.warning(f"Could not parse current from '{response}'")
            return response

    def set_channel_current(self, channel, current):
        """Set source current at specific channel"""
        if not self.visa_commands["set_channel_current"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        current = str(current * self.current_unit_mult)
        return self._write_message(
            self.visa_commands["set_channel_current"].format(channel=channel, current=current))


