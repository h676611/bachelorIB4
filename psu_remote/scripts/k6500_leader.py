import sys, os
sys.path.append(os.getcwd())

from helpers import common_parser, k6500_parser, check_dryrun
from src.helpers import get_logger
from src.mm_k6500 import K6500

"""
A script to open a message queue to forward messages to a
Keithley 6500 multimeter
"""

def make_parser():
    parser = common_parser()
    parser = k6500_parser(parser)
    parser.description = ("Set up a leader multimeter remote."
                          + " PSU can be reached through the port number of"
                          + " the leader PSU using ZMQ")
    return parser

def main(inargs=None):
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("k6500_leader", verbose=args.verbose,
                        log_level=args.log_level)

    logger.info("Connecting to PSU")
    psu = K6500(verbose=args.verbose)
    psu.connect_psu(mode="pyvisa", address=args.address)

    logger.info("Opening message queue on port {}".format(args.port))
    psu.start_queue(args.port)

    #Code block to keep the message queue open
    try:
        while True:
            pass
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt, exiting")


if __name__ == "__main__":
    main()
