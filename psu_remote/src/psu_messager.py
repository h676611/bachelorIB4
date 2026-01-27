#standard and third party python libraries
import pickle
import zmq

#local modules
from .helpers import check_port, get_logger

class PSUMessager():
    """A wrapper class for zmq, mimicking a power supply"""

    def __init__(self, port, remote_ip=None, verbose=False, log_level="INFO"):
        self.port = check_port(port)
        self.logger = get_logger("PSU_messager", verbose=verbose, log_level=log_level)
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.REQ)
        self.verbose = verbose
        self.remote_ip = remote_ip or "localhost"
        self.connection = "tcp://{}:{}".format(self.remote_ip, self.port)

    def connect(self):
        """Connect to socket"""
        self.socket.connect(self.connection)
        self.logger.info("Connected to PSU through {}".format(self.connection))

    def write(self, message):
        """Write a command to the socket"""
        message_dict = {"type": "write", "body": message}
        self.socket.send(pickle.dumps(message_dict))
        response = pickle.loads(self.socket.recv())
        return response

    def query(self, message):
        """Query a response from the socket"""
        message_dict = {"type": "query", "body": message}
        self.socket.send(pickle.dumps(message_dict))
        response = pickle.loads(self.socket.recv())
        return response

    def close(self):
        self.socket.disconnect(connection)
        self.logger.info("closed connection to {}".format(connection))
