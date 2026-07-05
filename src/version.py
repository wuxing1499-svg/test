import os
import json

__version__ = "1.0.0"
__build_date__ = "2026-07-05"


def get_version():
    return __version__


def get_build_info():
    info = {
        "version": __version__,
        "build_date": __build_date__,
    }
    build_info_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "build_info.json"
    )
    if os.path.exists(build_info_path):
        try:
            with open(build_info_path, "r") as f:
                data = json.load(f)
                info.update(data)
        except Exception:
            pass
    return info
