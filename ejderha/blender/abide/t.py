import sys,importlib
from view import *
def run(mod,fn,views,out,**k):
    M=importlib.import_module(mod);m=getattr(M,fn)();print('hide',m.hide);look(m,views,f'png/{out}.png',**k);return m
