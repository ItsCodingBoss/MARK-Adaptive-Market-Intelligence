"""

it check

Does the file exist?

Is it actually a regular file?

Is it a CSV file?

Is it within our maximum file-size limit?

Is its content readable as UTF-8 text?

Does it contain null bytes that indicate unexpected binary content?


"""


from pathlib import Path as path
import os
import hashlib
import csv


def check_file_exists(file_path: str) -> bool:
    