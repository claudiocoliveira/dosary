import re
from . import dt
def slugify(s): return re.sub(r"[^a-z0-9]+","_",s.lower()).strip("_")
