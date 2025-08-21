import glob
import os

from .Parser import Parser
from .ImageBuilder import ImageBuilder
from .PortalBuilder import PortalBuilder

class Dockerize():
    """ This class implements methods to create a docker image for any python script/module.

    :param str path: path/dir to the script/module
    """

    def __init__(self, path, level, base_image="python:3.13-slim"):
        self.level = level
        self.base_image = base_image

        if os.path.isdir(path):
            self.files = glob.glob(os.path.join(path, "**/*.py"), recursive=True)
            self.origin_dir = path
        elif os.path.isfile(path):
            self.files = [path]
            self.origin_dir = os.path.dirname(path)
        else:
            raise ValueError(f"The provided path '{path}' is not a directory nor a file.")

        self.parser = Parser()
        for f in self.files:
            self.parser.parse(f)

        #self.parser.display()
        #print("--------")
        #print(self.parser.get_imports_refined())

    def write_out(self):
        modules = self.parser.get_imports_refined()

        ib = ImageBuilder(self.origin_dir, self.base_image)
        ib.add_pips(modules)
        ib.add_mode(self.level)
        self.safe_path = ib.safe_dockerfile()

    def build_image(self, name):
        """ Automatically build the docker image

        If you are not root, this will request your password as it has to be called with sudo

        :param str name: name of the container as it will show up in docker
        """
        os.system(f"bash -c \"sudo docker build -t {name} {self.safe_path};bash\"")

    def build_portals(self):
        """ Build the frontend/client portal from the parsed data """
        portal = PortalBuilder("portal", self.origin_dir)
        portal.build_from_parser(self.parser)
        #portal.display()
        portal.safe_portals()