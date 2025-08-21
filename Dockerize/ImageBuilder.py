import os
import sys
import traceback
import re

class ImageBuilder:
    """ Implements the building of a Dockerfile """

    def __init__(self, origin_dir, base_image):
        self.origin_dir = origin_dir
        self.lines = [
            "# This Dockerfile has been build with dockerize",
            f"FROM {base_image}",
            "WORKDIR /app/",
            "RUN apt-get update",
            "RUN apt-get install -y cmake build-essential",
            "RUN apt-get install -y wget",
            "RUN pip install --upgrade pip setuptools wheel",
            "COPY . ."
        ]
        self.installed_modules = []

    def add_pips(self, modules):
        for m in modules:
            if m in self.installed_modules or self.module_is_builtin(m):
                continue # built in modules do not need to be installed with pip
            self.installed_modules.append(m)
            self.lines.append(f"RUN pip install {m}")

    def add_mode(self, level):
        if level == "cli":
            self.lines.append('CMD ["bash"]')
        elif level == "portal":
            self.lines.append("# Framework for running the integration")
            self.add_pips(["flask"])
            self.lines.append('CMD ["python","./_dockerize_host.py"]') # The entries in the list HAVE to be enwrapped in " not ', otherwise docker wont recognize them


    def safe_dockerfile(self, path=None):
        if path == None:
            path = self.origin_dir
        with open(os.path.join(path, "Dockerfile"), "w") as file:
            file.writelines("\n".join(self.lines))
        print(f"Dockerfile written to {path}")
        return path

    def module_is_builtin(self, module):
        """ Assert if a module is from the standard library or not. This method tries to import the module from an empty sys.path (after clearing up the string to prevent code injection). If it is successful, it must be a standard module.
        """
        sys.path = [os.path.dirname(traceback.__file__)]
        try:
            safe_module = re.sub(r'\W', '', module, flags=re.UNICODE)
            ev = f"import {safe_module}"
            exec(ev)
        except Exception:
            return False
        return True


if __name__=="__main__":
    ib = ImageBuilder("a")
    print(ib.module_is_builtin("pickle"))
    print(ib.module_is_builtin("os"))