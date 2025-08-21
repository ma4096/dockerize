import os

class PortalBuilder:
    """ Implements methods to build the client and host side portals

    Only gets called when Dockerize is called with level "integration"
    
    :param str module: name of the module being build
    :param optional|str address: network address of the backend side (e.g. "http://localhost:5000")
    """
    def __init__(self, module, origin, address="http://localhost:5000"):
        self.module = module
        self.origin = origin
        self.address = address
        self.clientlines = [
            "''' This file was build as the client side of a Dockerize integration '''",
            "#@@@ PARSER EXCLUDE",
            "import requests",
            "import pickle",
            "import uuid",
            "import base64",
            ""
        ]
        self.hostlines = [
            "''' This file was build as the host side of a Dockerize integration '''",
            "#@@@ PARSER EXCLUDE",
            "from flask import Flask, request",
            "import pickle",
            "import base64"
            "",
            "portal_backend = Flask(__name__)",
            "objects = {}",
            ""
        ]

    def build_from_parser(self, parser):
        """ Build the file from a parser object that read the corresponding module """
        self.hostlines += parser.imports # just import everything fuck it
        self.hostlines += [f"from {f} import {', '.join(parser.files[f])}" for f in parser.files]
        self.hostlines.append("")

        for d in parser.defs:
            n, a = parser.refine_name_and_args(d)
            self.clientlines += self.get_interface_lines_client(n, a)
            self.hostlines += self.get_interface_lines_host(n, a)
        for c in parser.classes.keys():
            self.clientlines += [
                f"class {c}:",
                "\t__instance__ = 0" # calling methods from a class (not instance) gets forwarded with instance=0, every instance otherwise gets a unique instance id
            ]
            for cm in parser.classes[c]:
                n, a = parser.refine_name_and_args(cm, clas=c)
                self.clientlines += self.get_interface_lines_client(n, a)
                self.hostlines += self.get_interface_lines_host(n, a)

        # add final lines to the client: garbage collector function
        self.clientlines += [
            "def portal_garbage_collector(obj):",
            "\tinstance = obj.__instance__ if obj != None else None",
            "\trequests.post('" + self.address + "/__gc__', json={'instance': instance})"
        ]

        # add final lines to the host: garbage collector and main
        self.hostlines += [
            "@portal_backend.route('/__gc__', methods=['POST'])",
            "def __gc__(): # manual garbage collector: just removes all instances if instance == None in json",
            "\tinstance = request.json['instance']",
            "\tit = [instance] if instance != None else list(objects.keys())",
            "\tfor k in it:",
            "\t\tdel objects[k]",
            "\treturn 'gAROLg=='",
            "",
            "if __name__=='__main__':",
            "\tportal_backend.run(host='0.0.0.0')" # 0.0.0.0 is for sure not the best configuration, but for fully local systems it is working.
        ]

    def get_interface_lines_client(self, name, args):
        """ Get the needed interface lines to send a request to the backend and unpickle the result
        
        :param str name: name of the method/function. For class methods use e.g. "myClass-myMethod"
        :param list<str> args: list of the argument names. Optional arguments can be passed as e.g. "n=100"
        :param optional|int indent: level of indentation of the definition line (0 for normal functions, 1 for class methods)
        :param optional|bool include_self: for class methods, also include the 'self' in the arguments list
        
        :return: list of str
        """
        shortname = name.split("-")[-1]
        arg_names = [a.split("=")[0] for a in args] # refine the name from optional arguments

        if shortname == "__init__": # instance should show up in the arg list in the def line, but not be transmitted to the host
            args.append("__instance__=None")

        hasInstance = False
        if "self" in arg_names:
            arg_names.remove("self")
            hasInstance = True

        indent = 0

        dump_list = [f'"{a}": base64.b64encode(pickle.dumps({a})).decode("ascii")' for a in arg_names]
        
        if "-" in name: # for class methods
            indent = 1
            dump_list.append("'__instance__': base64.b64encode(pickle.dumps(self.__instance__)).decode('ascii')" if hasInstance else "'__instance__': 'gARLAC4='") # encoded value of 0
        dumps_str = "{" + ', '.join(dump_list) + "}"

        ind_def = '\t'*indent # pull out as f-strings cant contain \
        ind_normal = '\t'*(indent+1)

        lines = [
            f"{ind_def}def {shortname}({', '.join(args)}):",
            f"{ind_normal}self.__instance__ = str(uuid.uuid4()) if __instance__ == None else str(__instance__)" if "__init__" == shortname else "",
            f"{ind_normal}args = {dumps_str}", # pickle arguments
            f"{ind_normal}res = requests.post('{self.address}/{name}', json=args)",
            f"{ind_normal}return pickle.loads(base64.b64decode(res.text))" if "__init__" != shortname else "",
            ""
        ]
        return lines

    def get_interface_lines_host(self, name, args):
        
        shortname = name.split("-")[-1]

        arg_names = [a.split("=")[0] for a in args] # refine the name from optional arguments
        if "self" in arg_names:
            arg_names.remove("self")
        if shortname == "__init__":
            arg_names.remove("__instance__")

        arg_call = ", ".join([f"{a}=pickle.loads(base64.b64decode(content['{a}']))" for a in arg_names])
        executer = ""

        nl = "\n" # f-strings cant contain \
        tab = "\t"
        isClassMethod = False
        if "-" in name: # class method
            classname = name.split("-")[0]
            isClassMethod = True
            if shortname == "__init__":
                executer = "\n".join([
                    f"res = None", # flask always needs a return, but init doesnt return something (returns None)
                    f"{tab}if instance in objects.keys() and str(instance) != 'common':", # if the instance already exists and is not the common instance, do not reinitialize it.
                    f"{tab*2}return 'gAROLg=='", # encoded None
                    f"{tab}objects[instance] = {classname}({arg_call})"  
                ])
            else:
                executer = f"res = objects[instance].{shortname}({arg_call}) if instance != 0 else {classname}.{shortname}({arg_call})"
        else: # normal functions
            executer = f"res = {shortname}({arg_call})"
            
        lines = [
            f"@portal_backend.route('/{name}', methods=['POST'])",
            f"def _{name.replace('-','_')}():",
            f"{tab}content = request.json",
            f"{tab}instance = pickle.loads(base64.b64decode(content['__instance__']))" if isClassMethod else "",
            f"{tab}{executer}", # in executer, res is defined
            f"{tab}return base64.b64encode(pickle.dumps(res)).decode('ascii')",
            ""
        ]
        return lines

    def display(self):
        print("CLIENT:")
        print("\n".join(self.clientlines))
        print("\n -------- \n HOST:")
        print("\n".join(self.hostlines))

    def safe_portals(self):
        clientpath = f"{self.module}.py"
        with open(clientpath, "w") as file:
            file.writelines("\n".join(self.clientlines))
        print(f"PORTALBUILDER: Frontend written to {clientpath}")

        hostpath = os.path.join(self.origin, "_dockerize_host.py")
        with open(hostpath, "w") as file:
            file.writelines("\n".join(self.hostlines))
        print(f"PORTALBUILDER: Backend written to {hostpath}")