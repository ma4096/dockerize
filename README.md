# dockerize
Build a docker image around a python package/program but makes it possible to include the package in your scripts as usual.

When using publicated code from research papers, they are often not well maintained/supported (especially if they are already a couple years old). This project enables to still run, and interface with, them as a docker container

This is not useful for high performance computing, but more in proof of concepts. If you need higher performance, this can be used to check if a project you found actually is promising enough to port to a modern environment.

## Prerequisites and limitations
A module providing the class of an object that is transferred between both sides must be imported on both sides (e.g a `numpy.ndarray` that is returned by a method ).

Currently with the full integration (argument level=portal) it is not possible to directly access object variables, consider using get/set methods.

The behaviour of functions/methods with `yield` statements is untested.

Currently, docstrings are not copied.

It does not work for "permanent" programs like servers/GUIs, as you would need some kind of stream/hardware connection.

## Levels
### Direct terminal interface: cli mode
Builds a docker image that you can run to get a command line interface with the app in a functional environment.

### Inclusion in other code: portal mode
The docker container can be build to host a tiny flask server to interface with your program. This project includes an API (based on `requests`) to make calls to the container.

The docker can be hosted with sessions (every object is unique), or with objects being singletons. As it uses a normal `http` api, it is possible to have the docker run anywhere on the network (you'd have to manually edit the flask server and docker image/container, currently it is implemented for localhost). 

## Security
This module uses `exec("import " + text)` when compiling the list of imports for the Dockerfile. This is a potential security risk, but every "non-word" character from the `text` is removed using a `regex`. This should hopefully prevent the execution of arbitrary code. The imported libraries must be inside the standard library (or the import is not successful, as the path is manipulated before), so that should also exclude loading dangerous libraries (more tests are needed).

In the communication between the client and host, objects are exchanged/(de)serialized with `pickle`. Make sure the address of the host is correct and the host is not reachable from unwanted clients. But as the host runs in a docker container, this should be a relatively low threat.

## Usage examples
See `usage_examples/README.md`.

## Installation
Clone the repository, have an python environment with `requests` and docker installed.