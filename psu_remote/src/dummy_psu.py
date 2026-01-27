from .helpers import get_logger

class DummyPSU():
    """A simple class mimicking a power supply unit

    Used for testing the PSU python class, used for remote controlling PSUs,
    without having an actual PSU for testing.
    """

    def __init__(self, verbose=False, log_level="INFO"):
        self.verbose = verbose
        self.logger = get_logger(__name__, verbose=verbose, log_level=log_level)
        self.connected = False
        self.channels = 4
        self.channel = 1
        self.active = [False for i in range(self.channels)]
        self.output = [False for i in range(self.channels)]
        self.voltages = [0.0 for i in range(self.channels)]
        self.currents = [0.0 for i in range(self.channels)]

    def connect(self):
        self.connected = True

    def write(self, message):
        self.logger.info("Dummy PSU writing {}".format(message))
        self.process_write(message)
        return message

    def query(self, message):
        if not self.connected:
            self.logger.error("PSU is not connected")
            raise
        self.logger.info("Dummy PSU querying: {}".format(message))
        response = self.process_query(message)
        self.logger.info("Dummy PSU returning response: {}".format(response))
        return response

    def process_write(self, message):
        if not self.connected:
            self.logger.error("Dummy PSU not connected!")
            raise
        key, val = message.split(":")
        val = float(val)
        if key == "SET CHANNEL":
            self.channel = int(val)
        elif key == "SET CHANNEL OUTPUT":
            self.active[self.channel - 1] == val
        elif key == "SET ALL OUTPUT":
            for index,channel in enumerate(self.output):
                if self.active[index]:
                    channel = True
        elif key == "SET VOLTAGE":
            self.voltages[self.channel - 1] = val
        elif key == "SET CURRENT":
            self.currents[self.channel - 1] = val
        else:
            pass #TODO some error handing?

    def process_query(self, message):
        if not self.connected:
            self.logger.error("Dummy PSU not connected!")
            raise
        if message == "GET CURRENT":
            return self.currents[self.channel - 1]
        elif message == "GET VOLTAGE":
            return self.voltages[self.channel - 1]
        elif message == "GET CHANNEL":
            return self.channel
        else:
            self.logger.error("Message not accepted")
            raise

    def close(self):
        self.connected = False
