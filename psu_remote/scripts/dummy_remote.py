import sys, os
sys.path.append(os.getcwd())

from src.psu import PSU
from helpers import common_parser, remote_parser, check_dryrun
from src.helpers import get_logger

def make_parser():
    parser = common_parser()
    parser = remote_parser(parser)
    parser.description = ("Command line control of the"
                          + " dummy power supply unit for testing")
    return parser

def main(inargs=None):
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("dummy_remote", verbose=args.verbose,
                        log_level=args.log_level)

    psu = PSU(verbose=args.verbose, log_level=args.log_level)
    psu.connect_psu("zmq", port=args.port)

    for arg in vars(args):
        if arg.startswith("set_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            getattr(psu, arg)(getattr(args, arg))
        if arg.startswith("get_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            print(getattr(psu, arg)())

if __name__ == "__main__":
    main()
