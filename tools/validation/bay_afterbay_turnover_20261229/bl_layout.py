"""Preserve the previous exact-copy convention before the seasonal replay."""

import runpy
from unittest.mock import patch

import az_model
from az_layout import same_copy

if __name__ == "__main__":
    with patch.object(az_model, "subset", same_copy):
        runpy.run_module("bl_run", run_name="__main__")
