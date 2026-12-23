"""

it check

Does the file exist?

Is it actually a regular file?

Is it a CSV file?

Is it within our maximum file-size limit?

Is its content readable as UTF-8 text?

Does it contain null bytes that indicate unexpected binary content?


"""


from pathlib import Path 
import os
import hashlib
import csv

# The one encoding MARK accepts for CSV files. Use this same constant when loading
# data (e.g. pd.read_csv(..., encoding=FILE_ENCODING)) so the check and the loader agree.
FILE_ENCODING = "utf-8-sig"


def check_file_exists(file_path: str) -> tuple[bool, str]:

    """
    Check if the file exists.
    and is this a notmal file?

    Args:
        file_path (str): The path to the file.

    """
    if not isinstance(file_path, str):
        raise ValueError("File path must be a string.")
    if Path(file_path).exists() and Path(file_path).is_file():
        return True, f"File '{file_path}' exists and is a regular file."
    else:
        return False, f"File '{file_path}' does not exist or is not a regular file."




def check_file_size(file_path: str, max_size:int=50) -> tuple[bool, str]:

    """ 
    
    check whether the file size is  within the limit
    Args:
            file_path (str): The path to the file.
            max_size (int): The maximum allowed file size in MB.

    """
    # uses bool  because bool is a subclass of int so if true  is 1 and false is 0
    if isinstance(max_size, bool) or not isinstance(max_size,int) or max_size <= 0:
        raise ValueError("Maximum file size must be a positive integer.")
    file = Path(file_path)
    try:
        file_size = file.stat().st_size/(1024**2)# converts bytes to MB
        if file_size == 0:
            raise FileNotFoundError(f"File '{file_path}' is empty.")
        if file_size > max_size:
            return False,f" File size exceeds the maximum limit of {max_size} MB."
        return True, f" File size is within the limit of {max_size} MB."
    except OSError as error:
        return False, f"File access error: {error}"


def check_file_extension(file_path: str, valid_extensions: tuple[str, ...]=(".csv",)) -> tuple[bool, str]:
    """"
    
    check whether the file extension is valid
    Args:
            file_path (str): The path to the file.
            valid_extensions (tuple[str, ...]): A tuple of valid file extensions.
    
    """
    if valid_extensions is None:
        valid_extensions = (".csv",)

    if not isinstance(valid_extensions, tuple):
        raise ValueError("Valid extensions must be a tuple.")

    if not valid_extensions:
        raise ValueError("Valid extensions tuple cannot be empty.")

    if not all(isinstance(ext, str) and ext.strip() for ext in valid_extensions):
        raise ValueError("Every extension must be a non-empty string.")



    file = Path(file_path)
    if file.suffix.lower() in valid_extensions:
        return True, f" File extension '{file.suffix}' is valid."
    else:
        return False, f"File extension '{file.suffix}' is not valid. Valid extensions are: {', '.join(valid_extensions)}."


def  check_file_encoding(file_path:str,encodings:tuple[str, ...]|None =None) -> tuple[bool, str]:
    """
    Check if the file is readable as UTF-8 text, with or without a BOM (utf-8-sig).

    Args:
        file_path (str): The path to the file.
        encodings (tuple[str, ...], optional): Encodings to try. Defaults to [FILE_ENCODING].

    Returns:
        tuple[bool, str]: A tuple containing a boolean indicating if the file is readable and a message.
    """


    if encodings is None:
        encodings = (FILE_ENCODING,)

    if not isinstance(encodings,tuple):
        raise ValueError ("Encoding must be a tuple.")

    if not encodings:
        raise ValueError("Encoding tuple cannot be empty.")
    if not all(isinstance(enc, str) and enc.strip() for enc in encodings):
        raise ValueError("Every encoding must be a non-empty string.")

    for encoding in encodings:
        encoding = encoding.strip()
        try:
            with open(file_path,"r", encoding=encoding) as f:
                while f.read(64 * 1024):
                    pass

            return True, f"File is readable with encoding '{encoding}'."

        except (UnicodeDecodeError, LookupError):
            continue

        except OSError as error:
            return False, f"File access error: {error}"

    return False, "File could not be decoded using any allowed encoding."


def check_binary_content (file_path: str|Path,chunk_size:int =64*1024) -> tuple[bool, str]:
    """
    Check if the file contains null bytes that indicate unexpected binary content.

    Args:
        file_path (str|Path): The path to the file.
        chunk_size (int): The size of chunks to read from the file.

    Returns:
        tuple[bool, str]: A tuple containing a boolean indicating if the file is free of null bytes and a message.
    """
    if not isinstance(chunk_size, int) or chunk_size <= 0 or isinstance(chunk_size, bool):
        raise ValueError("Chunk size must be a positive integer.")
    try :
        with open(file_path,"rb") as f:
            while chunk := f.read(chunk_size):
                if b'\x00' in chunk:
                    return False, "File contains null bytes, indicating unexpected binary content."
        return True, "File does not contain null bytes."
    except OSError as error:
        return False, f"File access error: {error}"


    

    

if __name__ == "__main__":
    with open ("bad_latin1.csv","wb") as f:
        f.write("Date,Close\n2024-01-01,café\n".encode("latin-1"))
    print(check_file_encoding("bad_latin1.csv"))
    with open("bom.csv", "wb") as f:
        f.write("﻿Date,Close\n".encode("utf-8"))
    print(check_file_encoding("bom.csv"))
    data = open("bom.csv", "rb").read(3)
    print(data)          # b'\xef\xbb\xbf'
    print(list(data))    # [239, 187, 191]