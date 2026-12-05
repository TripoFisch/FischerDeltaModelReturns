"""Apply the unchanged frozen selector to an explicitly named calendar plan."""
import argparse
from pathlib import Path
from select_events import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observations', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--plan', type=Path, required=True)
    args = parser.parse_args()
    run(args.observations, args.output, args.plan)
