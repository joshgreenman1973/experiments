# Shared loader: estimators (est.py) + panel builder (panels.py), as in the handoff.
import warnings; warnings.filterwarnings("ignore")
import os
_here=os.path.dirname(os.path.abspath(__file__))
__file__=os.path.join(_here,'est.py')
exec(open(os.path.join(_here,'est.py')).read())
exec(open(os.path.join(_here,'panels.py')).read())
