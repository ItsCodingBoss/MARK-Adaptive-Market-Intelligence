import mark.security_engine.file_security as fs


def validate_file(file_path :str, max_size:int=50, valid_extensions:tuple[str, ...]=(".csv",), chunk_size:int=64*1024) -> tuple[bool, str]:
    """
    Validate a file based on existence,  extension,size , binary content and encoding.

    Args:
        file_path (str): The path to the file.
        max_size (int): The maximum allowed file size in MB.
        valid_extensions (tuple[str, ...]): A tuple of valid file extensions.
        chunk_size (int): The size of chunks to read for binary content check.
        

        returns:
            tuple[bool, str]: A tuple containing a boolean indicating if the file is valid and a message.
    """
    checks = [lambda: fs.check_file_exists(file_path),
            lambda: fs.check_file_extension(file_path, valid_extensions),
            lambda: fs.check_file_size(file_path, max_size),
            lambda: fs.check_binary_content(file_path, chunk_size),
            lambda: fs.check_file_encoding(file_path)]

    for check in checks:
        ok , message = check()
        if not ok:
            return False, message

    return True, "File is valid, file passes all the checks."