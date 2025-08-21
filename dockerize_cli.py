import argparse

from Dockerize.Dockerize import Dockerize

parser = argparse.ArgumentParser(description="Create a docker image from any python script. Generates a docker image to install all dependencies and (optionally) ")
parser.add_argument("path", metavar="path", type=str, help="Path to a file or directory that should be inserted into the docker image.")
parser.add_argument("level", metavar="level", type=str, help="Select if the image should be for 'cli' or 'portal'.")
parser.add_argument("-i", "--image", type=str, nargs="?", const="python:3.13-slim", help="Base image the Docker image should include (default is python:3.13-slim)")

if __name__=="__main__":
    args = parser.parse_args()
    
    image = "python:3.13-slim"
    if args.image != None:
        image = args.image

    dock = Dockerize(args.path, args.level, image)
    dock.write_out() # writes Dockerfile at path
    #dock.build_image("dockerize")
    if args.level == "portal":
        dock.build_portals()
        print("Finished building everything specified.\nBuild the docker image with 'docker build -t [IMAGE NAME] ./[PATH]'\nAnd run with 'docker run --name [CONTAINER NAME] -p 5000:5000 -it [IMAGE NAME]'")

    else:
        print("Finished building everything specified.\nBuild the docker image with 'docker build -t [IMAGE NAME] ./[PATH]'\nAnd run with 'docker run --name [CONTAINER NAME] -it [IMAGE NAME]'")