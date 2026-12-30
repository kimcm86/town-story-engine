"""the eye ring of one friend as the film code shapes it at a lid angle, without Blender (the real code on stand-in objects)"""
import sys, types, math, os, re
import numpy as np
from geo import *
W='/tmp/claude-0/s/391583893702/scratchpad/bomi_wt/'
class V(np.ndarray): pass
mu=types.ModuleType('mathutils'); mu.Vector=lambda t: np.array(t,float); sys.modules['mathutils']=mu
class Data:
    def __init__(s,**a): s.a=a; s.n=len(next(iter(a.values())))
    def __len__(s): return s.n
    def foreach_get(s,k,q): q[:]=np.asarray(s.a[k]).ravel()
    def foreach_set(s,k,q): s.a[k]=np.asarray(q,float).reshape(np.asarray(s.a.get(k,q)).shape)
class At:
    def __init__(s,n,m,k): s.data=Data(**{k:np.zeros((n,m))}); s.domain='POINT'
class Ats(dict):
    def new(s,nm,t,dom): s[nm]=At(s.n,4 if 'COLOR' in t else 3,'color' if 'COLOR' in t else 'vector'); return s[nm]
class Rot:
    def __init__(s,M): s.M=M
    def to_matrix(s): return s.M
    def __iter__(s): return iter((0,0,0))
class Ob: pass
def mk(d,nm):
    o=Ob(); o.name=nm; o.type='MESH'; n=len(d['co']); m=Ob(); o.data=m
    m.vertices=Data(co=d['co'].copy()); m.corner_normals=Data(vector=d['vn'].copy()); m.loops=Data(vertex_index=np.arange(n))
    ca=At(n,4,'color'); ca.data.a['color']=d['cols']['Col'][2].copy(); m.color_attributes={'Col':ca}; m.attributes=Ats(); m.attributes.n=n
    if 'attr_rest' in d: m.attributes['rest']=At(n,3,'vector'); m.attributes['rest'].data.a['vector']=d['attr_rest'].copy()
    m.get=lambda k,z=None: d['props'].get(k,z); m.update=lambda:None
    m.normals_split_custom_set_from_vertices=lambda N: m.corner_normals.a.__setitem__('vector',np.array(N))
    o.location=np.array(d['loc'],float); o.scale=(1.,1.,1.); o.matrix_basis=d['mw'].copy(); o.visible_shadow=True
    return o
src=open(W+'bounce/render/toonlib.py').read(); G=dict(np=np,os=os,math=math)
exec(src[src.index('def _grow_rim('):src.index('def _grow_eyes(')],G)
k3=open(W+'blender/kids3d.py').read(); L=dict(np=np,os=os,math=math)
import textwrap
exec(textwrap.dedent(k3[k3.index('    def lid_lip('):k3.index('    def lid_face(')]),L)
def Rx(d): a=math.radians(d); return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
def pose(D,sd,up,lo,s=1.05,lip=True):
    lf=Ob(); lf.matrix_basis=D['lidframe_'+sd]['mw'].copy(); rim=mk(D['rim_'+sd],'rim_'+sd); cap=mk(D['cap_'+sd],'cap'); ld=mk(D['lidD_'+sd],'lidD')
    ok=G['_grow_rim'](rim,tuple(D['lidframe_'+sd]['loc']),s); assert ok
    lf.matrix_basis[:3,:3]*=s; ld.rotation_euler=Rot(Rx(lo)); me=Ob()
    if lip: L['lid_lip'](me,rim,ld,lf,cap,None)
    M=lf.matrix_basis; M0=D['lidframe_'+sd]['mw']; inv=np.linalg.inv
    out={'rim':(rim.data.vertices.a['co'].reshape(-1,3),rim.data.corner_normals.a['vector'].reshape(-1,3),rim.data.color_attributes['Col'].data.a['color'].reshape(-1,4))}
    for k,dg in (('lidD_',lo),('lidU_',up)): out[k]=(D[k+sd]['co']@Rx(dg).T@M[:3,:3].T+M[:3,3],None,None)
    E=D['eye_'+sd]['mw'].copy(); E[:3,:3]*=s; out['eye']=(D['eye_'+sd]['co']@E[:3,:3].T+E[:3,3],None,None)
    return out
