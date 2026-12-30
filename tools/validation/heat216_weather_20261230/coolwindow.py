"""The same offline single-donor removals using trailing 24-hour exchange."""

from functools import partial

from cooldonors import METHODS, calculate, report

if __name__ == "__main__":
    report("coolwindow", METHODS, partial(calculate, rolling=True))
