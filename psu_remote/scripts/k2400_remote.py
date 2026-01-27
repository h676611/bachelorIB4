import sys
import os
sys.path.append(os.getcwd())

from src.psu_k2400 import K2400
from helpers import common_parser, remote_parser, k2400_parser, check_dryrun
from src.helpers import get_logger


def make_parser():
    parser = common_parser()
    parser = k2400_parser(parser)
    parser = remote_parser(parser)
    parser.add_argument("--set-voltage-range", type=int, choices=[10, 100],
                    help="Fix source voltage range (10 or 100 V).")

    parser.description = (
        "Command line control of a Keithley 2400 power supply unit"
    )
    return parser


def main(inargs=None):
    """
    A script enabling control of Keithley 2400 PSU through the command line
    """
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("k2400_remote", verbose=args.verbose,
                        log_level=args.log_level)

    psu = K2400(args.verbose)
    psu.connect_psu(args.mode, args.address, args.port, args.remote)

    # Loop over parsed arguments and call corresponding PSU methods
    for arg in vars(args):
        # For 'set_something' arguments
        if arg.startswith("set_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            getattr(psu, arg)(getattr(args, arg))

        # For 'get_something' arguments
        if arg.startswith("get_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            response = getattr(psu, arg)()
            
            try:
                if isinstance(response, float):
                    numeric_value = response
                elif isinstance(response, str):
                    numeric_value = float(response.split(",")[0])
                else:
                    raise TypeError(f"Unexpected response type: {type(response)}")
           
                print(numeric_value)

            except (ValueError, TypeError) as e:
                logger.error(f"Could not parse numeric value from response: {response}")
                raise e


if __name__ == "__main__":
    main()

