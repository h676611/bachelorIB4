import logging
import numpy as np
import os
import time


def check_port(port):
    """Check validity of portnumber and harmonise type"""
    if type(port) == str:
        port = int(port)
    if port < 1023 or port > 99999:
        raise ValueError("Invalid port number")
    return port

def inclusive_range(start, end, step):
    if start > end and step > 0:
        step = -step
    lst = [i for i in np.arange(start, end+step, step)]
    if start < end:
        lst = [i for i in lst if i >= start and i < end]
    elif start > end:
        lst = [i for i in lst if i <= start and i > end]
    if end not in lst:
        lst.append(end)
    return lst

def get_logger(module_name, log_level="INFO", folder="logs", verbose=False):
    """create a logger object"""
    logformat = "%(asctime)s %(name)-16s %(levelname)-8s %(message)s"
    dateformat = "%Y-%m-%d %H:%M:%S"
    log_folder = folder
    if not os.path.exists(log_folder):
        os.makedirs(log_folder)
    log_file = os.path.join(log_folder, time.strftime("%Y-%m-%d") + ".log")
    logging.basicConfig(
        filename=log_file,
        level=log_level,
        format=logformat,
        datefmt=dateformat,
    )
    logger = logging.getLogger(module_name)

    if verbose and not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
        consoleHandler = logging.StreamHandler()
        consoleHandler.setFormatter(logging.Formatter(logformat, dateformat))
        logger.addHandler(consoleHandler)
    return logger
