import hashlib
import os
import shutil


def get_disk_usage(path="/"):
    try:
        total, used, free = shutil.disk_usage(path)

        return {
            "path": path,
            "total_gb": round(total / (1024 ** 3), 2),
            "used_gb": round(used / (1024 ** 3), 2),
            "free_gb": round(free / (1024 ** 3), 2),
            "used_percent": round((used / total) * 100, 2),
        }

    except Exception as e:
        return {
            "error": str(e)
        }


def hash_file(path):
    sha256 = hashlib.sha256()

    try:
        with open(path, "rb") as file:

            while chunk := file.read(8192):
                sha256.update(chunk)

        return {
            "file": path,
            "algorithm": "SHA-256",
            "hash": sha256.hexdigest(),
        }

    except FileNotFoundError:

        return {
            "error": f"File not found: {path}"
        }

    except PermissionError:

        return {
            "error": f"Permission denied: {path}"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def list_files(path=".", extension=None):
    results = []

    try:

        path = os.path.expanduser(path)

        for root, dirs, files in os.walk(path):

            for filename in files:

                full_path = os.path.join(
                    root,
                    filename
                )

                if extension:

                    if not filename.lower().endswith(
                        extension.lower()
                    ):
                        continue

                results.append(full_path)

        return {
            "path": path,
            "count": len(results),
            "files": results
        }

    except PermissionError:

        return {
            "error": f"Permission denied: {path}"
        }

    except FileNotFoundError:

        return {
            "error": f"Path not found: {path}"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def read_file(path):
    try:

        path = os.path.expanduser(path)

        if not os.path.isfile(path):

            return {
                "error": f"Not a file: {path}"
            }

        size = os.path.getsize(path)

        if size > 1024 * 1024:

            return {
                "error": (
                    "File is larger than 1 MB. "
                    "Refusing to read the entire file."
                )
            }

        with open(
            path,
            "r",
            encoding="utf-8",
            errors="replace"
        ) as file:

            content = file.read()

        return {
            "file": path,
            "size_bytes": size,
            "content": content
        }

    except FileNotFoundError:

        return {
            "error": f"File not found: {path}"
        }

    except PermissionError:

        return {
            "error": f"Permission denied: {path}"
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def search_files(path, query):
    results = []

    try:

        path = os.path.expanduser(path)

        for root, dirs, files in os.walk(path):

            for filename in files:

                full_path = os.path.join(
                    root,
                    filename
                )

                if not os.path.isfile(full_path):
                    continue

                try:

                    size = os.path.getsize(full_path)

                    if size > 1024 * 1024:
                        continue

                    with open(
                        full_path,
                        "r",
                        encoding="utf-8",
                        errors="ignore"
                    ) as file:

                        for line_number, line in enumerate(
                            file,
                            start=1
                        ):

                            if query.lower() in line.lower():

                                results.append({
                                    "file": full_path,
                                    "line": line_number,
                                    "text": line.strip()
                                })

                except (
                    UnicodeDecodeError,
                    PermissionError,
                    OSError
                ):
                    continue

        return {
            "path": path,
            "query": query,
            "matches": len(results),
            "results": results[:100]
        }

    except Exception as e:

        return {
            "error": str(e)
        }
