import sys
import os

class Parser:
    """ This parser searches for `import ` and `def ` in a provided file path and returns a set for each. Also stores them all in object variables (list imports and list defs) without duplicates.
    """

    def __init__(self):
        self.imports = []
        self.defs = []
        self.classes = {}
        self.files = {} # matching files to defined classes and functions
        pass
    
    def parse(self, path):
        i,d,c,cm = 0,0,0,0 # tracking the numbers of newly registered imports, definitons, classes and their methods
        local_classes, local_defs = [], [] # list of all functions and classes defined in this file

        present_class = False
        with open(path, "r") as file:
            for line in file:
                # skip marked files
                if "#@@@ PARSER EXCLUDE" in line:
                    return

                # remove comments with #
                line = line.split("#")[0]
                if line[:6] == "class ":
                    # find classes and their methods
                    clas = self.handle_class_definition(line)
                    if clas not in self.classes.keys():
                        self.classes[clas] = []
                        local_classes.append(clas)
                        present_class = clas
                        c += 1
                    else:
                        raise AssertionError(f"There is already a class with the name {clas} in the parsed classes: {self.classes.keys()}. Exception thrown when parsing {path}")
                
                elif present_class and len(line.lstrip()) != len(line) and line.strip()[:4] == "def ":
                    # class methods
                    if line.strip() not in self.classes[present_class]:
                        self.classes[present_class].append(line.strip())
                        cm += 1

                elif line[:4] == "def ": # only methods defined standalone
                    if line not in self.defs:
                        self.defs.append(line.strip())
                        local_defs.append(line.strip())
                        d += 1

                elif line[:7] == "import " or line[:5] == "from ":
                    if line not in self.imports:
                        self.imports.append(line.strip())
                        i += 1

        # refine local definitions
        # classes are already refined
        local_defs_refined = [self.refine_name_and_args(l, name_only=True) for l in local_defs]

        filename = os.path.basename(path)[:-3]
        self.files[filename] = local_classes + local_defs_refined

        print(f"PARSER: found {c:2d} classes with {cm:2d} methods, {i:2d} imported modules and {d:2d} standalone definitions in file {path}")

    def handle_class_definition(self, line):
        if "(" in line: # if the class inherits from another
            return line.split("(")[0][6:]
        else: # if it does not inherit
            return line.strip()[6:-1]

    def display(self):
        for i in self.imports:
            print(i)
        for d in self.defs:
            print(d)
        for c in self.classes:
            print(f"class {c}():")
            for cm in self.classes[c]:
                print(f"\t{cm}")

    def get_imports_refined(self):
        """ Gets the unique (external) module names from all found import lines. Removes all internal imports, useful for compiling a list of modules to install.  Parsable import statements:

        import os
        import numpy as np
        from matplotlib.pyplot import plt
        import os, sys as s, pandas as pd, PIL # fucking ugly who does that??

        from .Parser import Parser # this will get ignored/filtered out, as local imports dont need to get installed

        """
    
        cleaned = []
        for i in self.imports:
            if "," not in i:
                refined = i.split(" ")[1].split(".")[0]
                if len(refined) != 0:
                    cleaned.append(refined)
            else: # importing multiple in one line
                for num,j in enumerate(i.split(",")):
                    jl = j.strip().split(" ")
                    if num == 0:
                        refined = jl[1].strip()
                    else:
                        refined = jl[0].strip()

                    cleaned.append(refined)
        #print(cleaned)
        return list(set(cleaned)) # remove duplicates

    def refine_name_and_args(self, line, clas=None, name_only=False):
        """ Gets a list of args and the name in "class-method" format from a line in file like "\tdef method(self, arg1, arg2='example')". Optional arguments keep their default value.
        The argument "self" gets removed if clas != None
        
        :param optional|str clas: name of the parenting class of the method
        :returns: tuple of name (str) and args (list of str)
        """
        split = line.split("(")
        name = split[0].strip()[4:]

        args = [a.strip() for a in split[1].strip()[:-2].split(",")]
        
        if clas != None:
            name = f"{clas}-{name}"
            #if "self" in args:
            #    args.remove("self")
        
        if name_only:
            return name

        return name, args