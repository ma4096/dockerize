# Usage examples
This folder contains examples for the two main usecases. All files that are usually generated are also already included.

The main call to build is always with `dockerize_cli.py` (use `python dockerize_cli.py -h` for help).

## Example cli
If you only want to get the dockerfile for using your python script in a docker container (e.g. `example_cli/script.py`).
In this directory:
```bash
python ../dockerize_cli.py example_cli cli
```
This generates `example_cli/Dockerfile`.
Now you can build and run the docker image/container:
```bash
docker build -t example-image ./example_cli
docker run --name example-container -it example-image
```
This prompts you with a terminal of the container, where you can run `python script.py` to run the script.

## Example portal
This is the main use case for simple/stupid distributed computing.
If you e.g. want to use the `example_portal/database.py` in a script but want it to persist between threads/scripts or your usecase needs odd libraries that you cant install locally (e.g. tensorflow<2.0 while the rest of your project needs tensorflow=>2.0). For the last case you may need to individually edit the generated `Dockerfile` according to special requirements to your case.

For the example, generate the `Dockerfile`, the host (`_dockerize_host.py`, starts when the container launches) and the client (`portal.py`) using
```bash
python ../dockerize_cli.py example_portal portal
```
Go on to build and launch the docker image/container:
```bash
docker build -t example-image ./example_cli
docker run --name example-container -p 5000:5000 -it example-image
```
With minor changes to the script using the dockerized module (here `example_portal_user.py`), you can use the dockerized module just like it was defined originally.

### Garbage collection
Please keep in mind, that the host currently has NO automatic garbage collection, so objects are just stored until the container is restartet or the manual garbage collection (`portal.portal_garbage_collector(obj)`) is called.

See `example_portal_user.py` for an example.

If you have e.g. a loop and create a lot of objects (but only one at a time and they don't get stored outside of the loop), you can use `__instance__="common"`.  An object with this instance will always get overwritten when another one with the same instance is initialised. All other instances (instance names) do not get overwritten on the server when a new object with the same instance name on is defined client side.