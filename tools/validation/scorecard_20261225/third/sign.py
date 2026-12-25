"""Test the published campaign entry point, including the opposite wind."""

from support import experiment, save

if __name__ == "__main__":
    r = experiment(150).benchmark_bosporus_2layer()
    print(r)
    save("sign", r)
