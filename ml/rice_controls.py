"""Fetch only the independently licensed rice control archive."""
from ml.rice_inventory import CONTROLS, fetch

if __name__ == "__main__":
    fetch(CONTROLS)
