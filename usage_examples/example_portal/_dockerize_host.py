''' This file was build as the host side of a Dockerize integration '''
#@@@ PARSER EXCLUDE
from flask import Flask, request
import pickle
import base64
portal_backend = Flask(__name__)
objects = {}

import numpy as np
import pandas as pd
from database import Database

@portal_backend.route('/Database-__init__', methods=['POST'])
def _Database___init__():
	content = request.json
	instance = pickle.loads(base64.b64decode(content['__instance__']))
	res = None
	if instance in objects.keys() and str(instance) != 'common':
		return 'gAROLg=='
	objects[instance] = Database(rows=pickle.loads(base64.b64decode(content['rows'])))
	return base64.b64encode(pickle.dumps(res)).decode('ascii')

@portal_backend.route('/Database-add_row', methods=['POST'])
def _Database_add_row():
	content = request.json
	instance = pickle.loads(base64.b64decode(content['__instance__']))
	res = objects[instance].add_row(row=pickle.loads(base64.b64decode(content['row']))) if instance != 0 else Database.add_row(row=pickle.loads(base64.b64decode(content['row'])))
	return base64.b64encode(pickle.dumps(res)).decode('ascii')

@portal_backend.route('/Database-get_df', methods=['POST'])
def _Database_get_df():
	content = request.json
	instance = pickle.loads(base64.b64decode(content['__instance__']))
	res = objects[instance].get_df() if instance != 0 else Database.get_df()
	return base64.b64encode(pickle.dumps(res)).decode('ascii')

@portal_backend.route('/Database-get_entry', methods=['POST'])
def _Database_get_entry():
	content = request.json
	instance = pickle.loads(base64.b64decode(content['__instance__']))
	res = objects[instance].get_entry(index=pickle.loads(base64.b64decode(content['index']))) if instance != 0 else Database.get_entry(index=pickle.loads(base64.b64decode(content['index'])))
	return base64.b64encode(pickle.dumps(res)).decode('ascii')

@portal_backend.route('/__gc__', methods=['POST'])
def __gc__(): # manual garbage collector: just removes all instances if instance == None in json
	instance = request.json['instance']
	it = [instance] if instance != None else list(objects.keys())
	for k in it:
		del objects[k]
	return 'gAROLg=='

if __name__=='__main__':
	portal_backend.run(host='0.0.0.0')