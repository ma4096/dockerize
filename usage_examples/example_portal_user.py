import pandas as pd

# the portal file is generated, the example_portal.database is the original script. 
#from example_portal.database import Database
from portal import Database, portal_garbage_collector

# The arguments of the init are only relevant when calling the first time (when the object is actually initialised on the host, afterwards they only have to be there for syntax reasons)
# Leave out __instance__ to create a unique instance
# __instance__ is only available with the portal imported Database
#b = Database(["Name", "Age", "Height"]) # local behaviour
b = Database(["Name", "Age", "Height"], __instance__="shared-database-1") # cloud behaviour
b.add_row(["John", 26, 1.80])
c = Database(["a","b"])

df = b.get_df()
print("Full database:\n", df)
print("Last entry:\n", b.get_entry(len(df)-1))

portal_garbage_collector(c) # this removes the Database c from the host. Call portal_garbage_collector(None) to remove EVERY object. This can be done with every object originating from a class imported with portal.