import sys, os
sys.path.append(os.getcwd())

from helpers import common_parser, k2450_parser, check_dryrun
from src.helpers import get_logger
from src.psu_k2450 import K2450


def make_parser():
    parser = common_parser()
    parser = k2450_parser(parser)
    parser.description = ("Set up a leader power supply remote."
                          + " PSU can be reached through the port number of"
                          + " the leader PSU using ZMQ")
    return parser

def main(inargs=None):
    """
    A script to open a message queue to forward messages to a Keithley 2450
    PSU
    """
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("k2450_leader", verbose=args.verbose,
                        log_level=args.log_level)

    logger.info("Connecting to PSU")
    psu = K2450(verbose=args.verbose)
    psu.connect_psu(args.mode, args.address)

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
