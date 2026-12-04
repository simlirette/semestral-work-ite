"""Entry point of the Simulink model generator.

Run with:
    python main.py "y'' + 3y' = u"
    python main.py "2x'' + 0.5x' + 8x = F" --name spring

The program reads the equation, asks the user to confirm how it was
understood, then writes a MATLAB script that builds the Simulink
model.
"""

import argparse
import sys
from pathlib import Path

from src.block_model import build_block_model
from src.confirmation import ask_confirmation
from src.matlab_generator import check_model_name, write_script
from src.parser import EquationError, parse_system

# Shown at the end of "python main.py -h", ready to copy.
EXAMPLES = """examples:
  python main.py "2x'' + 0.5x' + 8x = F" --name spring
  python main.py "y'' + 2y'^3 + y = u"
  python main.py "x'' + 0.5x' + 9.81sin(x) = F" --name pendulum
  python main.py "y''' + 5y'' + 2y' + y + z = u ; z'' + z' + z + y = v"
"""


def build_argument_parser() -> argparse.ArgumentParser:
    """Define the command-line options."""
    # argparse reads what the user typed after "python main.py" and writes the
    # help text by itself. The equation is required, the options start with "--".
    parser = argparse.ArgumentParser(
        description="Generate a reference Simulink model from a differential equation.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("equation", help="equation(s) with derivatives written as y', y'', ...; "
                                         "separate several equations with ';'")
    parser.add_argument("--name", default="my_model",
                        help="name of the Simulink model (default: my_model)")
    parser.add_argument("--output", default="output",
                        help="folder where the MATLAB script is written (default: output)")
    return parser


def main(arguments=None) -> int:
    """Run the program and return the exit code (0 = success)."""
    # "arguments" is None when run from the terminal: argparse then reads what
    # was typed. It can also be a list, to call main() from Python.
    options = build_argument_parser().parse_args(arguments)
    # Step 1: read everything. Any mistake stops the program with a clear message
    # and exit code 1 (1 = something went wrong, 0 = success).
    try:
        check_model_name(options.name)
        system = parse_system(options.equation)
    except (EquationError, ValueError) as error:
        print(f"Error: {error}")
        return 1

    # Step 2: show the equations and ask the user. "n" stops before building anything.
    if not ask_confirmation(system):
        print("Stopped. Check how the equation is written and try again.")
        return 1

    # Step 3: build the blocks, then write the MATLAB script with the equation
    # as a comment at the top.
    model = build_block_model(system)
    script = write_script(model, Path(options.output), options.name, system.sources)
    print(f"\nMATLAB script written: {script}")
    print(f"Run it in MATLAB to create {options.name}.slx in the same folder.")
    return 0


# Only runs when the file is started directly (python main.py), not when
# it is imported by a test.
if __name__ == "__main__":
    sys.exit(main())
