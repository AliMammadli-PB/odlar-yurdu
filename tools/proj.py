import sys,os;sys.path.insert(0,'/home/user/baku/ejderha/blender/abide');os.chdir('/home/user/baku')
import numpy as np,data as D
class Cam:
    def __init__(s,z,i,W=None):
        s.R=z['R'][i].astype(float);s.p=z['P'][i];s.f=float(z['f'][i]);s.w=float(z['w'][i]);s.h=float(z['h'][i]);s.k=(W/s.w) if W else 1.;s.g=float(D.h(s.p[0],s.p[1]));s.hc=1.6
    def px(s,x,z,y):  # y: yerdən mütləq hündürlük
        v=np.stack([np.asarray(x)-s.p[0],-(np.asarray(z)-s.p[1]),np.asarray(y)-(s.g+s.hc)],-1)@s.R.T;q=v[...,2];m=max(s.w,s.h)
        return (v[...,0]/q*s.f*m+s.w/2)*s.k,(v[...,1]/q*s.f*m+s.h/2)*s.k,q
