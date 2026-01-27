import sys, os
sys.path.append(os.getcwd())

from helpers import common_parser, check_dryrun
from src.helpers import get_logger
from src.psu import PSU


def make_parser():
    parser = common_parser()
    parser.description = ("Set up a leader PSU remote."
                          + " PSU can be reached through the port number of"
                          + " the leader PSU using ZMQ")
    return parser

def main(inargs=None):
    """
    A script to open a message queue to forward messages to the
    dummy psu. Used for debugging.
    """
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("dummy_leader", verbose=args.verbose,
                        log_level=args.log_level)
    logger.info("Connecting to PSU")
    psu = PSU(verbose=args.verbose,log_level=args.log_level)
    psu.connect_psu(mode="dummy")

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
