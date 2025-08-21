''' This file was build as the client side of a Dockerize integration '''
#@@@ PARSER EXCLUDE
import requests
import pickle
import uuid
import base64

class Database:
	__instance__ = 0
	def __init__(self, rows, __instance__=None):
		self.__instance__ = str(uuid.uuid4()) if __instance__ == None else str(__instance__)
		args = {"rows": base64.b64encode(pickle.dumps(rows)).decode("ascii"), '__instance__': base64.b64encode(pickle.dumps(self.__instance__)).decode('ascii')}
		res = requests.post('http://localhost:5000/Database-__init__', json=args)


	def add_row(self, row):

		args = {"row": base64.b64encode(pickle.dumps(row)).decode("ascii"), '__instance__': base64.b64encode(pickle.dumps(self.__instance__)).decode('ascii')}
		res = requests.post('http://localhost:5000/Database-add_row', json=args)
		return pickle.loads(base64.b64decode(res.text))

	def get_df(self):

		args = {'__instance__': base64.b64encode(pickle.dumps(self.__instance__)).decode('ascii')}
		res = requests.post('http://localhost:5000/Database-get_df', json=args)
		return pickle.loads(base64.b64decode(res.text))

	def get_entry(self, index):

		args = {"index": base64.b64encode(pickle.dumps(index)).decode("ascii"), '__instance__': base64.b64encode(pickle.dumps(self.__instance__)).decode('ascii')}
		res = requests.post('http://localhost:5000/Database-get_entry', json=args)
		return pickle.loads(base64.b64decode(res.text))

def portal_garbage_collector(obj):
	instance = obj.__instance__ if obj != None else None
	requests.post('http://localhost:5000/__gc__', json={'instance': instance})