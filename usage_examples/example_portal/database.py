""" Example file: example_portal/databse.py """
import numpy as np
import pandas as pd

class Database:
    """ This is a small example of a database implemented for dockerize """

    def __init__(self, rows):
        self.df = pd.DataFrame(columns=rows)

    def add_row(self, row):
        self.df.loc[len(self.df)] = row

    def get_df(self): # at the moment, get and set methods are needed, as dockerize portals cant access class/object variables
        return self.df

    def get_entry(self, index):
        return self.df.loc[index]