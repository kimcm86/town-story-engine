import json
# nubi_ball staging v2 (after pass-2 review loop 1): faces big, groups in a diagonal (depth, not width),
# every named action inside the frame, sleeper already lying (dur 0.01) when a beat continues.
L=[l for l in open('scripts/nubi_ball.txt').read().strip().split('\n')]
TREE={"prop":"big_tree","name":"tree","pos":[-8.5,-6.5,0]}
SLIDE={"prop":"slide","name":"slide","pos":[8.5,-9.0,0]}
SAND={"prop":"sandbox","name":"sandbox","pos":[-2.0,-3.0,0]}
PILLOW={"prop":"soccer_ball","name":"ball","pos":[-2.0,-1.6,0.45]}
def LIE(dur=0.01, **k):
    d={"who":"mellow","do":"sleep","x":-2.0,"y":-4.2,"z":0.55,"yaw":0,"belly":True,"at":0,"dur":dur}; d.update(k); return d
def B(i, place, do, shots, props=(), **kw):
    b={"text":L[i],"set":"kids_meadow","life":[0,0],"place":place,"do":do,"shots":shots}
    if props: b["props"]=list(props)
    b.update(kw); return b
def sh(on,size="medium",h="shoulder",az=0,at=0,**k):
    d={"at":at,"on":on,"size":size,"height":h,"az":az}; d.update(k); return d
F=lambda who,face,at=0:{"who":who,"do":"face","face":face,"at":at}
GROUP={"nubi":[1.2,1.5,0],"moko":[-1.2,-1.5,5],"lolo":[-3.6,-4.5,10]}     # one diagonal into the screen (one_cookie)
beats=[
 # 0 hook: Nubi runs in to the lens, stops, shock
 B(0,{"nubi":[-0.5,-7,10]},
   [{"who":"nubi","do":"run","to":[1.2,1.5],"at":0},{"who":"nubi","do":"shock","at":"w2"},F("nubi","sad","w3"),
    {"who":"nubi","do":"look","turn":25,"at":"w4"}],
   [sh("nubi","medium",az=10,follow=True)],[TREE,SLIDE],sfx=[["whoosh","w0",0.4]],
   not_shown={"ball":"the ball is lost: Nubi cannot find it","soccer":"the ball is lost"}),
 B(1,{"nubi":[1.2,1.5,0]},
   [F("nubi","sad"),{"who":"nubi","do":"look","turn":-25,"at":"w1"},{"who":"nubi","do":"look","turn":25,"at":"w4"}],
   [sh("nubi","close",az=-10)],[TREE,SLIDE],not_shown={"ball":"he is asking where it is: it is still lost"}),
 # 2 friends run in from behind, line up in a diagonal
 B(2,{"nubi":[1.2,1.5,0],"moko":[-1.8,-4.5,-5],"lolo":[-4.5,-7.6,-10]},
   [{"who":"moko","do":"run","to":[-1.2,-1.5],"at":0},{"who":"lolo","do":"run","to":[-3.6,-4.5],"at":0},
    F("nubi","sad"),F("moko","happy","w3"),F("lolo","happy","w3"),F("nubi","happy","w4")],
   [sh(["nubi","moko","lolo"],"medium","chest",az=15,world_az=True,pose_at="w3")],[TREE,SLIDE]),
 # 3 moko beside the tree trunk, peeks around it
 B(3,{"moko":[-5.4,-6.0,0]},
   [{"who":"moko","do":"hop","at":0},{"who":"moko","do":"look","turn":-35,"at":"w2"},F("moko","confused","w2")],
   [sh(["moko","prop:tree"],"medium","chest",az=-20,world_az=True)],[TREE,SLIDE]),
 B(4,{"moko":[-5.4,-6.0,0]},
   [F("moko","sad"),{"who":"moko","do":"look","turn":20,"at":"w1"}],
   [sh("moko","close",az=-25,world_az=True)],[TREE,SLIDE]),
 # 5 lolo bends to look under the slide (slide seen side-on behind her)
 B(5,{"lolo":[5.0,-4.5,10]},
   [{"who":"lolo","do":"hop","at":0},{"who":"lolo","do":"look","turn":-25,"nod":20,"at":"w2"},F("lolo","confused","w2")],
   [sh(["lolo","prop:slide"],"medium","chest",az=-40,world_az=True),sh("lolo","medium","chest",az=-40,at="w2",world_az=True)],[TREE,SLIDE]),
 B(6,{"lolo":[5.0,-5.0,20]},
   [F("lolo","sad"),{"who":"lolo","do":"look","turn":20,"at":"w2"}],
   [sh("lolo","close",az=15,world_az=True)],[TREE,SLIDE]),
 # 7 nubi sits down sad
 B(7,{"nubi":[1.2,1.5,0]},
   [{"who":"nubi","do":"sit","on":"floor","at":"w0"},F("nubi","sad","w2")],
   [sh("nubi","medium",az=20),sh("nubi","medium","chest",az=-15,at="w3")],[TREE,SLIDE]),
 # 8 lolo comes to him and waves
 B(8,{"nubi":[1.6,1.5,-10],"lolo":[-2.6,-0.6,25]},
   [{"who":"nubi","do":"sit","on":"floor","at":0},F("nubi","sad"),
    {"who":"lolo","do":"wave","at":"w1"},F("lolo","happy","w1"),F("nubi","happy","w6")],
   [sh(["nubi","lolo"],"medium","chest",az=0,world_az=True)],[TREE,SLIDE],
   not_shown={"give":"'give up' (do not stop trying), not handing something over"}),
 B(9,GROUP,
   [{"who":"moko","do":"look","turn":25,"nod":15,"at":"w3"},{"who":"lolo","do":"look","turn":-25,"nod":-15,"at":"w4"},
    {"who":"nubi","do":"look","turn":-25,"nod":15,"at":"w3"},{"who":"nubi","do":"look","turn":20,"nod":-15,"at":"w4"}],
   [sh(["nubi","moko","lolo"],"medium","chest",az=0,world_az=True)],[TREE,SLIDE]),
 B(10,GROUP,
   [{"who":"nubi","do":"shock","at":"w3"},{"who":"moko","do":"shock","at":"w3+0.1"},{"who":"lolo","do":"shock","at":"w3+0.2"},
    F("nubi","confused","w4")],
   [sh(["nubi","moko","lolo"],"medium","chest",az=0,world_az=True)],[TREE,SLIDE]),
 # 11 the reveal: mellow asleep in the sandbox, seen from a high camera
 B(11,{"mellow":[-2,-3,0]},
   [LIE(0.01)],[sh("mellow","medium","shoulder",az=10,world_az=True)],[SAND,PILLOW]),
 B(12,{"mellow":[-2,-3,0]},[LIE(0.01)],[sh(["mellow","prop:ball"],"close","shoulder",az=-15,world_az=True)],[SAND,PILLOW]),
 B(13,{"mellow":[-2,-3,0],"nubi":[4.0,2.0,35],"moko":[5.6,-1.5,35],"lolo":[7.2,-5.0,35]},
   [LIE(0.01),F("nubi","shock","w1"),F("nubi","joy","w2"),F("moko","joy","w2"),F("lolo","grin","w5")],
   [sh(["mellow","prop:ball"],"medium","shoulder",az=-25,world_az=True),
    sh(["nubi","moko","lolo"],"medium","chest",az=-20,at="w3",world_az=True)],[SAND,PILLOW]),
 # 14 mellow wakes: sits up facing the lens, stretches
 B(14,{"mellow":[-2,-2.6,0]},
   [{"who":"mellow","do":"sit","on":"floor","at":0},F("mellow","sleep"),
    {"who":"mellow","do":"pose","pose":"both_arms_up","face":"shock","at":"w1"},F("mellow","happy","w4")],
   [sh("mellow","medium","shoulder",az=0,world_az=True)],[SAND,dict(PILLOW,pos=[-4.4,-1.6,0.55])]),
 # 15 mellow (standing at the sandbox) shows the ball
 B(15,{"mellow":[0.8,2.4,0]},
   [{"who":"mellow","do":"hold","item":"ball","at":0},F("mellow","happy")],
   [sh("mellow","medium","shoulder",az=0,world_az=True)],[SAND]),
 # 16 give: both in frame, nubi deeper (diagonal), camera from the front-left
 B(16,{"mellow":[2.6,1.2,0],"nubi":[-1.8,-2.6,-30]},
   [{"who":"mellow","do":"hold","item":"ball","at":0,"until":"w4"},F("mellow","happy"),{"who":"mellow","do":"give","to":"nubi","item":"ball","at":"w4"},
    F("nubi","joy","w4")],
   [sh("mellow","medium","shoulder",az=0,world_az=True),sh("nubi","medium","shoulder",az=-20,at="w2",world_az=True)],[SAND]),
 B(17,{"nubi":[2.1,1.8,-5],"moko":[0.3,0.1,0],"lolo":[-1.5,-1.5,5],"mellow":[-3.9,-3.0,10]},
   [{"who":"nubi","do":"hold","item":"ball","at":0},F("nubi","joy"),{"who":"nubi","do":"jump","at":"w1"},
    F("moko","joy","w4"),F("lolo","joy","w4"),F("mellow","happy","w4")],
   [sh("nubi","medium","shoulder",az=10),sh(["nubi","moko","lolo","mellow"],"medium","chest",az=15,at="w4",world_az=True)],[SAND]),
 # 18 warm ending: all four together, happy hops
 B(18,{"nubi":[2.1,1.8,-5],"moko":[0.3,0.1,0],"lolo":[-1.5,-1.5,5],"mellow":[-3.9,-3.0,10]},
   [{"who":"nubi","do":"hold","item":"ball","at":0},{"who":"moko","do":"hop","at":"w1"},{"who":"lolo","do":"wave","at":"w2"},
    {"who":"mellow","do":"wave","at":"w3"},{"who":"nubi","do":"hop","at":"w4"},
    F("moko","joy"),F("lolo","joy"),F("mellow","happy"),F("nubi","joy")],
   [sh(["nubi","moko","lolo","mellow"],"medium","chest",az=15,world_az=True)],[SAND]),
]
plan={"cast":{k:k for k in ["nubi","moko","lolo","mellow"]},"beats":beats}
json.dump(plan,open('bounce/clips/nubi_ball/plan.json','w'),indent=1)
print(len(beats))
