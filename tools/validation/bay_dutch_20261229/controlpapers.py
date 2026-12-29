"""A second archive for open tide-control papers. Never turn off TLS checks."""

import sys
from time import sleep

from volume import fetch

PAPERS = {
    "pub249": "https://publications.deltares.nl/Pub249.pdf",
    "pub254": "https://publications.deltares.nl/Pub254.pdf",
}


if __name__ == "__main__":
    for key in sys.argv[1:]:
        fetch(key, PAPERS[key])
        sleep(3)
