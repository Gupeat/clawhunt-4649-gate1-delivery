"""rework2 standing two-figure choreography, baked at 24fps across 720 frames."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
from ember_lib import TAU, smoothstep
from ember_set import torch_radius, JAR_H, jar_radius, jar_point, jar_normal_out, TORCH_HEAD_S, BRUSH_LEN
from ember_rig import FINGER_NAMES, WRIST_FRAC
import ember_old as O
PI=math.pi; tr=O.tr; bump=O.bump; face_expr=O.face_expr; CURL=O.CURL; curl_blend=O.curl_blend; rframe=O.rframe; path_frames=O.path_frames; lerp_frame=O.lerp_frame; key_light_data=O.key_light_data; key_mat_input=O.key_mat_input; key_alpha=O.key_alpha
BASE_A=Vector((-0.30,0.0,0.0)); YAW_A=24.0
BASE_B=Vector((0.400,-0.040,0.0)); YAW_B=-28.0
JAR_REST=Vector((0.0,-0.095,1.020))
build_lights=O.build_lights

def jar_l_at(f):
    return tr([(1,JAR_REST),(589,JAR_REST),(596,JAR_REST+Vector((0,.003,.012))),(605,JAR_REST+Vector((.010,.010,.044))),(612,JAR_REST+Vector((.022,.018,.064))),(625,JAR_REST+Vector((.046,.026,.084))),(640,JAR_REST+Vector((.063,.030,.092))),(662,JAR_REST+Vector((.071,.032,.095))),(690,JAR_REST+Vector((.075,.032,.095))),(720,JAR_REST+Vector((.075,.032,.095)))],f)

# torch root state: held upright-left, carried to centre to be quenched, then laid at front-left lip
TORCH_REST_BUTT=Vector((-0.115,-0.255,1.037)); TORCH_REST_T=Vector((-.985,-.16,.02)).normalized()
_HK=[(1,(-.535,-.12,1.73),(.12,.04,.991)),(30,(-.537,-.12,1.732),(.12,.04,.991)),(45,(-.53,-.125,1.735),(.11,.04,.992)),(68,(-.54,-.13,1.745),(.10,.045,.993)),(78,(-.545,-.125,1.755),(.09,.04,.994)),(95,(-.51,-.105,1.71),(.11,.03,.993)),(125,(-.48,-.07,1.69),(.12,.02,.992)),(150,(-.43,-.06,1.675),(.10,.02,.994)),(170,(-.37,-.065,1.65),(.08,.01,.996)),(186,(-.32,-.065,1.625),(.06,.005,.998)),(200,(-.265,-.07,1.60),(.05,0,.998)),(220,(-.19,-.075,1.585),(.04,0,.999)),(246,(-.115,-.075,1.57),(.04,0,.9992)),(270,(-.07,-.075,1.555),(.03,0,.9995)),(298,(-.06,-.075,1.54),(.02,0,.9998)),(315,(-.06,-.075,1.545),(.02,0,.9998)),(340,(-.07,-.075,1.525),(0,0,1)),(360,(-.08,-.08,1.51),(-.02,0,.9998)),(364,(-.195,-.125,1.465),(-.16,-.04,.986))]
TORCH_KEYS=[]
for _f,_h,_t in _HK:
    _T=Vector(_t).normalized(); _H=Vector(_h)
    TORCH_KEYS.append((_f,_H-_T*TORCH_HEAD_S,_T))
TORCH_KEYS += [(372,Vector((-.175,-.19,1.10)),Vector((-.62,-.22,.75)).normalized()),(382,Vector((-.125,-.235,1.045)),Vector((-.95,-.17,.10)).normalized()),(392,TORCH_REST_BUTT.copy(),TORCH_REST_T.copy())]
def torch_state(f):
    if f>=392: return TORCH_REST_BUTT.copy(),TORCH_REST_T.copy()
    for i in range(len(TORCH_KEYS)-1):
        f0,b0,t0=TORCH_KEYS[i]; f1,b1,t1=TORCH_KEYS[i+1]
        if f<=f1:
            s=smoothstep((f-f0)/(f1-f0)); return b0.lerp(b1,s),t0.lerp(t1,s).normalized()
    return TORCH_REST_BUTT.copy(),TORCH_REST_T.copy()

def rest_hands(rig):
    out={}
    for sfx in ("L","R"):
        h=rig.spec["hands"][sfx]; hs=rig.spec["hs"]
        c=h["wrist"]+h["d"]*(WRIST_FRAC*hs)
        out[sfx]=(rig.A@c, rig.Arot@h["d"], rig.Arot@h["n"])
    return out

# brush AC-P03: real jar strokes f1-90, then gripped in B's right hand through f389.
# The carry frame and the pocket frame are both rigidly attached to the posed spine_03 bone,
# so the prop follows B's real body motion (never a fixed world rest). f361-389 slides it into
# the left-chest vest pocket; from f389 it is seated there until f720.
CARRY_PALM_LOCAL=Vector((-.12,-.185,1.095)); CARRY_T_LOCAL=Vector((-.05,-.10,.994)).normalized()
GRIP_H0=Vector((-.22,-.42,-.88))
def _blend_matrix(M0,M1,s):
    if s<=0.0: return M0.copy()
    if s>=1.0: return M1.copy()
    root=M0.to_translation().lerp(M1.to_translation(),s)
    q=M0.to_quaternion().slerp(M1.to_quaternion(),s)
    return Matrix.Translation(root)@q.to_matrix().to_4x4()
def carry_matrix(rigB):
    M=getattr(rigB,'_brush_carry_rest',None)
    if M is None:
        T=(rigB.Arot@CARRY_T_LOCAL).normalized(); C=rigB.A@CARRY_PALM_LOCAL
        hs=rigB.spec['hs']; w=-T; d=(GRIP_H0-w*GRIP_H0.dot(w)).normalized(); n=w.cross(d).normalized()
        root=C-T*.085+n*(0.0080+WRIST_FRAC*hs+0.0008)
        M=Matrix.Translation(root)@T.to_track_quat('Z','Y').to_matrix().to_4x4()
        rigB._brush_carry_rest=M
    return rigB.world_matrix_of_rest_frame('spine_03',M)
def brush_matrix(f,jl,rigB):
    if f<=90:
        tip,T=O.brush_raw(f,jl,rigB); return Matrix.Translation(tip-T*BRUSH_LEN)@T.to_track_quat('Z','Y').to_matrix().to_4x4()
    tip,T=O.brush_raw(90,jl,rigB)
    M0=Matrix.Translation(tip-T*BRUSH_LEN)@T.to_track_quat('Z','Y').to_matrix().to_4x4()
    M_carry=carry_matrix(rigB)
    if f<120: return _blend_matrix(M0,M_carry,smoothstep((f-90)/30.0))
    M_pocket=O.pocket_brush_matrix(rigB,rigB.spec['S'])
    if f<361: return M_carry
    if f>=389: return M_pocket
    return _blend_matrix(M_carry,M_pocket,smoothstep((f-361)/28.0))

# B right reaches to A left hand covering it at theta -120deg, frozen jar-local geometry
def cover_target(jl,f):
    fr,pr=O.b_right_cover(None,None,jl,f); return fr,pr
def curl_cover_pressed(pr):
    base=O.CURL_DEF["cover"]; out={}
    for fn in FINGER_NAMES:
        v=base[fn]; k=5.0*pr
        if fn=="thumb": k*=.5
        out[fn]=(v[0]+k*.55,v[1]+k,v[2]+k*.7)
    return out

# A left comfort target: B near/right upper shoulder, palm settling from above
COMFORT_C=Vector((.245,.000,1.255)); COMFORT_N=Vector((-.28,.38,-.88)).normalized(); COMFORT_D=Vector((.78,.30,-.52))
def comfort_frame(extra=0.0):
    n=COMFORT_N.copy(); d=(COMFORT_D-n*n.dot(COMFORT_D)).normalized(); C=COMFORT_C+Vector((0,0,extra))
    return rframe(C,d,n)

def cam_state(which,f):
    t=(f-1)/24.0
    if which=="S01":
        s=smoothstep((f-1)/179.0)
        pos=Vector((-.18,-3.78,1.39)).lerp(Vector((-.06,-3.50,1.35)),s)+Vector((.035*math.sin(PI*s),0,.006*math.sin(PI*s)))
        tgt=Vector((-.015,-.025,1.038)).lerp(Vector((-.01,-.035,1.045)),s)
        return pos,tgt
    if which=="S02":
        s=smoothstep(min(1.0,max(0.0,(f-181)/150.0)))
        pos=Vector((-.10,-2.22,1.52)).lerp(Vector((-.02,-2.10,1.47)),s)
        tgt=Vector((-.03,-.04,1.40)).lerp(Vector((-.02,-.06,1.40)),s)
        hold=smoothstep((f-320)/16.0); br=Vector((.003*math.sin(TAU*t/3.6),0,.005*math.sin(TAU*t/3.2)))
        return pos+Vector((.025*math.sin(PI*s),0,0))+br*hold,tgt+Vector((0,0,.003*math.sin(TAU*t/3.2)))*hold
    if which=="S03":
        u=smoothstep((f-361)/124.0); v=smoothstep((f-511)/29.0)
        pos=Vector((-.035,-2.14,1.41)).lerp(Vector((-.02,-2.02,1.39)),u)+Vector((.012*math.sin(PI*u),0,.010*v))
        tgt=Vector((.015,-.055,1.215)).lerp(Vector((.015,-.055,1.235)),u)+Vector((0,0,.008*v))
        return pos,tgt
    u=smoothstep((f-576)/84.0)
    pos=Vector((-.06,-2.20,1.44)).lerp(Vector((-.025,-2.08,1.42)),u)
    tgt=Vector((.02,-.05,1.28)).lerp(Vector((.02,-.045,1.30)),u)
    w=smoothstep((f-541)/16.0); br=Vector((.003*math.sin(TAU*t/3.8),0,.005*math.sin(TAU*t/3.3+.5)))
    return pos+br*(.35+.65*w),tgt+Vector((0,0,.003*math.sin(TAU*t/3.3)))*w

def poseA(rig,f,aL,aR,cL,cR):
    p=tr([(1,(0,0,0)),(180,(0,0,0)),(220,(.015,-.02,0)),(270,(.018,-.04,-.006)),(298,(.02,-.05,-.008)),(315,(.01,-.03,-.004)),(360,(0,-.012,0)),(392,(.012,-.025,-.004)),(422,(.032,-.06,-.012)),(471,(.025,-.044,-.009)),(492,(.020,-.038,-.009)),(540,(.020,-.038,-.009)),(590,(.026,-.047,-.010)),(630,(.028,-.05,-.011)),(662,(.03,-.035,-.008)),(684,(.045,-.025,-.006)),(720,(.046,-.024,-.005))],f)
    body={}
    body["pelvis_delta"]=p
    body["pelvis"]=tr([(1,(0,0,0)),(246,(2,0,0)),(298,(3,0,0)),(360,(1,0,0)),(452,(3,0,1)),(540,(3,0,1)),(630,(2,0,1)),(684,(2,-1,3)),(720,(2,-1,3))],f)
    P=tr([(1,6),(30,5),(55,7),(78,10),(90,6),(110,4),(150,5),(180,6),(220,8),(246,10),(270,12),(298,13),(315,9),(330,6),(360,4),(392,7),(410,9),(422,10),(471,8.5),(492,8.5),(540,8.5),(590,9),(630,9),(662,8),(676,7),(684,6),(720,6)],f)
    R=tr([(1,0),(78,-1),(110,0),(246,0),(360,0),(422,1),(500,2),(590,2),(630,1),(662,2),(684,5),(720,5)],f)
    Y=tr([(1,1),(78,3),(110,0),(181,0),(246,-2),(298,-3),(360,0),(392,0),(422,2),(500,2),(590,1),(630,1),(662,3),(684,7),(720,7)],f)
    body["spine"]=[(P*.30,R*.25,Y*.20),(P*.34,R*.35,Y*.35),(P*.36,R*.40,Y*.45)]
    an=O.tr(O.A_NECK,f); ah=O.tr(O.A_HEAD,f); wa=smoothstep((f-476)/22.0)*(1-smoothstep((f-540)/26.0))
    an=(an[0]*(1-wa)+min(an[0],13.0)*wa,an[1],an[2]); ah=(ah[0]*(1-wa)+min(ah[0],8.0)*wa,ah[1],ah[2])
    body["neck"]=an; body["head"]=ah; body["jaw"]=tr([(1,2),(78,7),(95,4),(125,3),(180,2),(228,3),(270,6),(285,8),(298,6),(310,2),(360,2),(422,3),(471,3),(492,4),(510,2),(540,3),(576,3),(590,3),(618,3),(640,2),(676,4),(695,2),(720,2)],f)
    raise_mm=tr([(1,.8),(78,3.2),(125,1.0),(180,1.2),(246,1.8),(285,3.4),(298,4.4),(320,2.0),(360,1.2),(422,.8),(452,1.4),(492,1.8),(540,1.5),(576,1.6),(619,2.0),(650,2.8),(676,3.6),(692,3.4),(720,3.0)],f)
    furrow=tr([(1,0),(78,0),(246,.2),(285,.5),(298,.8),(320,.3),(360,.15),(422,-.1),(492,-.2),(576,0),(640,.15),(676,-.1),(720,-.1)],f)
    upper=tr([(1,.15),(78,.7),(186,.2),(285,-.2),(298,.5),(320,.1),(422,-.35),(492,-.25),(576,-.2),(619,-.3),(650,-.2),(676,-.4),(720,-.45)],f)
    lower=tr([(1,.15),(78,.35),(285,.2),(298,.4),(360,.2),(422,.15),(452,.3),(492,.4),(576,.45),(619,.65),(650,.85),(676,1.25),(720,1.35)],f)
    smile=tr([(1,.15),(78,.25),(125,.35),(180,.15),(246,.05),(298,-.1),(320,0),(360,.05),(422,.1),(471,.2),(492,.3),(576,.25),(619,.4),(650,.55),(676,.85),(692,.9),(720,.95)],f)
    frown=tr([(1,0),(298,.25),(360,.05),(422,.02),(720,0)],f)
    lk=tr(O.A_LOOK,f); body["expr"]=face_expr(raise_mm,furrow,upper,lower,smile,frown,lk[0],lk[1])
    breath=math.sin(TAU*f/76.0+.4); effort=tr([(1,0),(78,1.2),(110,0),(298,-.4),(360,0),(452,.5),(500,.9),(590,1.1),(630,.6),(676,-.5),(720,-.6)],f)
    body["clav"]={"L":(effort+.5*breath,1.0+effort),"R":(effort+.5*breath,1.0+effort*.5)}
    body["hands"]={"L":{"palm":aL[0],"d":aL[1],"n":aL[2]},"R":{"palm":aR[0],"d":aR[1],"n":aR[2]}}
    body["fingers"]={"L":cL,"R":cR}; body["poles"]={"L":Vector((-.15,.20,-1.0)),"R":Vector((-.38,.12,-1.0))}
    return body

def poseB(rig,f,bL,bR,cL,cR):
    body={}
    body["pelvis_delta"]=tr([(1,(0,0,-.004)),(78,(.003,-.01,-.007)),(112,(0,0,-.002)),(181,(0,-.010,-.006)),(228,(-.004,-.022,-.012)),(270,(-.008,-.036,-.018)),(298,(-.010,-.046,-.022)),(320,(-.004,-.028,-.013)),(360,(0,-.010,-.004)),(392,(-.004,-.018,-.009)),(422,(-.01,-.034,-.016)),(452,(-.015,-.052,-.024)),(492,(-.018,-.06,-.028)),(540,(-.015,-.06,-.028)),(590,(-.015,-.056,-.026)),(619,(-.012,-.048,-.022)),(648,(-.008,-.038,-.018)),(676,(-.004,-.024,-.01)),(700,(-.002,-.018,-.006)),(720,(-.002,-.016,-.005))],f)
    body["pelvis"]=tr([(1,(2,0,0)),(78,(4,0,0)),(112,(1,0,0)),(181,(2,0,0)),(246,(4,0,0)),(298,(6,0,0)),(360,(3,0,0)),(452,(7,0,0)),(500,(8,0,0)),(576,(7,0,0)),(619,(5,0,0)),(720,(2,0,0))],f)
    P=tr([(1,9),(60,11),(78,9),(100,6),(130,10),(181,12),(211,13),(246,15),(285,17),(298,18),(320,13),(360,10),(392,11),(422,12),(452,11),(480,10.5),(500,10),(540,11.5),(576,12),(600,12),(619,13),(648,12),(662,11),(676,10),(690,8),(720,8)],f)
    R=tr([(1,0),(78,-1),(112,0),(246,0),(360,-.5),(392,-1),(452,-.8),(500,-1),(576,-1),(619,-1),(648,-.5),(676,0),(720,0)],f)
    Y=tr([(1,0),(78,4),(112,2),(181,0),(246,1),(298,0),(360,-2),(392,-4),(452,-5),(500,-6),(576,-6),(619,-6),(648,-4),(676,-2),(720,0)],f)
    body["spine"]=[(P*.28,R*.25,Y*.20),(P*.34,R*.35,Y*.35),(P*.38,R*.40,Y*.45)]
    nk=O.tr(O.B_NECK,f); hd=O.tr(O.B_HEAD,f)
    # ponytail: keep B upright during blind hand-cover so jar and stacked hands stay visible; authored cap only, not a QA relaxation
    wu=smoothstep((f-372)/20.0)
    if wu>0.0:
        nk=(nk[0]*(1-wu)+min(nk[0],6.0)*wu,nk[1],nk[2]); hd=(hd[0]*(1-wu)+min(hd[0],5.2)*wu,hd[1],hd[2])
    body["neck"]=nk; body["head"]=hd; body["jaw"]=tr([(1,2),(78,6),(100,3),(140,2),(180,2),(228,2),(270,4),(285,5),(298,3),(315,2),(360,1.5),(422,2),(452,2),(492,3),(500,3),(540,2),(576,3),(590,3),(618,2),(640,1),(662,2),(684,4),(700,2),(720,2)],f)
    raise_mm=tr([(1,.4),(70,1.5),(78,3.0),(95,2.4),(112,1.4),(181,.8),(228,.5),(270,1.0),(298,3.0),(320,2),(360,1),(392,.4),(422,.2),(452,1.2),(492,1.8),(540,1.2),(576,1.5),(600,2.0),(618,1.5),(640,1.2),(662,1.4),(680,2.6),(695,2.2),(720,2.0)],f)
    furrow=tr([(1,0),(78,0),(246,.4),(285,.7),(298,1.0),(330,.4),(360,.2),(422,.1),(452,.2),(492,.4),(540,.2),(600,.3),(640,.1),(662,0),(720,0)],f)
    upper=tr([(1,.2),(78,.55),(112,.35),(181,.2),(285,-.15),(298,.8),(330,.4),(360,.2),(422,-.1),(452,-.4),(492,-.6),(540,-.5),(576,-.3),(600,-.2),(618,-.4),(640,-.6),(662,-.8),(684,-1.4),(700,-1.6),(720,-1.5)],f)
    lower=tr([(1,.15),(78,.3),(112,.3),(298,.2),(360,.2),(422,.3),(452,.5),(492,.8),(540,.6),(576,.6),(600,.7),(618,.9),(640,1.0),(662,1.1),(684,1.8),(700,2.0),(720,2.0)],f)
    smile=tr([(1,.05),(78,.15),(100,.4),(115,.3),(140,.15),(181,.05),(228,-.1),(270,-.2),(298,-.3),(330,-.15),(360,0),(392,.05),(422,.15),(452,.3),(492,.45),(520,.4),(576,.3),(600,.4),(618,.55),(640,.65),(662,.8),(684,1.2),(700,1.3),(720,1.3)],f)
    frown=tr([(1,0),(246,.1),(298,.4),(330,.15),(360,.05),(422,0),(720,0)],f)
    lk=tr(O.B_LOOK,f); body["expr"]=face_expr(raise_mm,furrow,upper,lower,smile,frown,lk[0],lk[1])
    breath=math.sin(TAU*f/68.0+1.3); effort=tr([(1,0),(78,1.0),(112,.1),(246,.4),(298,-.4),(360,0),(452,.3),(500,.8),(576,1.2),(619,.8),(648,.4),(684,-.4),(720,-.5)],f)
    body["clav"]={"L":(effort+.5*breath,1.0+effort*.8),"R":(effort+.5*breath+1.0,2.2+effort*.8)}
    body["hands"]={"L":{"palm":bL[0],"d":bL[1],"n":bL[2]},"R":{"palm":bR[0],"d":bR[1],"n":bR[2]}}
    body["fingers"]={"L":cL,"R":cR}; body["poles"]={"L":Vector((.34,.14,-1.0)),"R":Vector((.04,.16,-1.0))}
    return body

def a_torch_frame(rigA,f):
    butt,T=torch_state(f); G=butt+T*TORCH_GRIP_S; r=torch_radius(TORCH_GRIP_S); hs=rigA.spec["hs"]
    h0=rigA.Arot@Vector((0.10,-1.0,-0.04)); C,d,n=O.grip_frame_right(G,T,h0,+1,r,hs,eps=0.0008)
    if f>=364:
        s=smoothstep((f-364)/24.0); nl=Vector((.10,.95,.28)); nl=(nl-T*T.dot(nl)).normalized(); dl=(T-nl*nl.dot(T)).normalized()
        Cl=G-nl*(r+WRIST_FRAC*hs+0.0008); C=C.lerp(Cl,s); d=d.lerp(dl,s).normalized(); n=n.lerp(nl,s); n=(n-d*d.dot(n)).normalized()
    return rframe(C,d,n)
TORCH_GRIP_S=.235

def stage(f,ctx,lights):
    torch=ctx["torch"]; jl=ctx["jar"].location.copy(); butt,T=torch_state(f); t=(f-1)/24.0
    root=torch["root"]; root.rotation_mode="QUATERNION"; root.location=butt; root.rotation_quaternion=T.to_track_quat("Z","Y")
    root.keyframe_insert("location",frame=f); root.keyframe_insert("rotation_quaternion",frame=f)
    Mroot=Matrix.Translation(butt)@T.to_track_quat("Z","Y").to_matrix().to_4x4()
    burn=(f<=297); fl=torch["flame_root"]; wd=O.wind(f)
    collapse=tr([(1,1.0),(250,1.0),(270,.87),(285,.70),(297,.55),(298,0.0)],f,smooth=True)
    dance=1.0+.045*math.sin(TAU*4.2*t)+.03*math.sin(TAU*6.7*t+.8)
    if burn:
        fl.scale=(collapse*dance*(1+.14*wd),collapse*dance*.94,collapse*(1+.26*wd)*(1+.05*math.sin(TAU*3.4*t))); fl.rotation_euler=(0,math.radians(-20*wd-3*wd*math.sin(TAU*5*t)),0)
    else:
        fl.scale=(.001,.001,.001); fl.rotation_euler=(0,0,0)
    fl.keyframe_insert("scale",frame=f); fl.keyframe_insert("rotation_euler",frame=f)
    for nm,k1 in (("FX_Torch_Flame_Core",(1.0,1.0,1.0)),("FX_Torch_Flame_Mid",(1.06,1.04,1.02)),("FX_Torch_Flame_Outer",(1.1,1.08,1.03))):
        co=bpy.data.objects.get(nm)
        if co is not None and burn:
            wob=1.0+.055*math.sin(TAU*(4.6+.7*k1[0])*t+k1[1]); co.scale=(wob,wob*(.98+.025*math.sin(TAU*5.1*t+k1[2])),1+(wob-1)*1.8); co.location=(.010*wd*math.sin(TAU*5.2*t+k1[1]),0,0); co.keyframe_insert("scale",frame=f); co.keyframe_insert("location",frame=f)
    em=torch["embers"]; sp=torch["specks"]
    for ob in (em,sp): ob.rotation_mode="XYZ"
    if 298<=f<=389:
        ph=(f-298)/91.0; pulse=.58+.42*math.sin(TAU*(f-298)/9.5)*(.6+.4*math.sin(TAU*(f-298)/23.0)); decay=(1.0-smoothstep(ph))**.75; s=max(.65,1+.05*math.sin(TAU*(f-298)/11.0)); em.scale=(s,s,s); em.rotation_euler=(0,0,.02*(f-298)); key_mat_input("MAT_Ember","Emission Strength",f,max(0,5.5*pulse*decay)); key_mat_input("MAT_Ember_Hot","Emission Strength",f,max(0,9.0*pulse*decay))
    else:
        key_mat_input("MAT_Ember","Emission Strength",f,0.0); key_mat_input("MAT_Ember_Hot","Emission Strength",f,0.0); em.scale=(1,1,1); em.rotation_euler=(0,0,0)
    em.keyframe_insert("scale",frame=f); em.keyframe_insert("rotation_euler",frame=f)
    if burn:
        sp.rotation_euler=(0,0,t*1.15); sp.location=(.008*math.sin(TAU*1.3*t),.006*math.cos(TAU*1.1*t),.03*(t*.9%1.0)/.1*.055+.02*math.sin(TAU*2*t)); key_mat_input("MAT_Ember","Emission Strength",f,4.0+1.0*math.sin(TAU*4*t)); key_mat_input("MAT_Ember_Hot","Emission Strength",f,9.0+2.0*math.sin(TAU*6*t+1))
    sp.keyframe_insert("rotation_euler",frame=f); sp.keyframe_insert("location",frame=f)
    head=butt+T*TORCH_HEAD_S
    for k,so in enumerate(torch["smoke"]):
        if f>=286:
            age=(f-286)/24.0; grow=tr([(286,.15),(298,.42),(312,.82),(340,1.0),(720,1.0)],f); sway=.035*math.sin(TAU*age/4.6+k*1.7); tilt=Vector((sway+.03*k*(-1)**k,.015*math.sin(TAU*age/5.3+k),0)); desired=Matrix.Translation(head+Vector((0,0,.035))+Vector((.03*k,-.02*k,0)))@(Euler((tilt.x,tilt.y,TAU*age/15+k*2.1),"XYZ")).to_matrix().to_4x4()@Matrix.Diagonal((1+.12*age*(k+1)*.3,1+.12*age*(k+1)*.3,grow*(.95+.08*k),1.0)); loc,quat,scl=(Mroot.inverted()@desired).decompose(); so.location=loc; so.rotation_mode="QUATERNION"; so.rotation_quaternion=quat; so.scale=scl
        else: so.location=(0,0,0); so.rotation_quaternion=(1,0,0,0); so.scale=(.001,.001,.001)
        so.keyframe_insert("location",frame=f); so.keyframe_insert("rotation_quaternion",frame=f); so.keyframe_insert("scale",frame=f)
    key_alpha("MAT_Torch_Smoke",f,tr([(1,0.0),(285,0.0),(292,.035),(300,.065),(318,.075),(360,.065),(390,.05),(420,.042),(520,.032),(600,.027),(720,.023)],f,smooth=True))
    dust=bpy.data.objects.get("FX_Dust_Motes")
    if dust is not None:
        dust.rotation_mode="XYZ"; dust.rotation_euler=(0,0,t*.018); dust.location=(.03*math.sin(TAU*t/9),0,.02*math.sin(TAU*t/5.5+.4)+tr([(1,0),(576,0),(640,.055),(720,.05)],f)); dust.keyframe_insert("rotation_euler",frame=f); dust.keyframe_insert("location",frame=f)
    key_mat_input("MAT_Dust","Emission Strength",f,tr([(1,.5),(60,.72),(246,.55),(298,.32),(330,.55),(540,.75),(586,.95),(640,2.0),(720,1.8)],f))
    rip=bpy.data.objects.get("FX_Ripples")
    if rip is not None:
        cyc=((f-1)%96)/96.0; s=.55+.75*cyc; rip.scale=(s,s,1); rip.keyframe_insert("scale",frame=f)
    key_alpha("MAT_Shaft",f,max(0,min(1,tr([(1,0),(540,0),(576,.012),(618,.024),(645,.036),(668,.04),(700,.036),(720,.036)],f))))
    key_mat_input("MAT_Shaft","Emission Strength",f,tr([(1,0),(560,0),(618,.18),(668,.32),(720,.28)],f))
    key_mat_input("MAT_Shaft_Warm","Emission Strength",f,tr([(1,.35),(100,.5),(200,.42),(246,.28),(298,.04),(392,0),(600,0),(680,.22),(720,.22)],f))
    key_alpha("MAT_Shaft_Warm",f,tr([(1,.035),(100,.04),(200,.032),(246,.025),(300,0),(720,0)],f))
    key_mat_input("MAT_Fissure_Glow","Emission Strength",f,tr([(1,.12),(298,.12),(340,.45),(500,.4),(576,.5),(618,2.0),(650,4.2),(690,3.8),(720,3.8)],f))
    key_mat_input("MAT_Jar_Spiral","Emission Strength",f,tr([(1,.08),(298,.08),(340,.2),(500,.16),(600,.2),(630,.3),(640,.8),(655,2.2),(668,4.0),(686,3.6),(720,3.6)],f))
    g=lights.get("gold")
    if g is not None:
        g.location=jl+Vector((0.0,-.62,.42)); aim=(jl+Vector((0,-.02,.36)))-g.location; g.rotation_mode="QUATERNION"; g.rotation_quaternion=aim.normalized().to_track_quat("-Z","Y"); g.keyframe_insert("location",frame=f); g.keyframe_insert("rotation_quaternion",frame=f); key_light_data(g,f,tr([(1,0),(632,0),(642,22),(656,55),(668,88),(686,78),(720,78)],f))
    # Warm torch-light gives way to blue rim after the snuff; a short ember afterglow keeps faces readable.
    warm=(1.0-smoothstep((f-260)/38.0)) if f>=260 else 1.0
    if f>=298: warm=0.0
    flare=1.0+.85*bump(f,78.0,16.0)+.10*bump(f,140.0,18.0); flk=O.flicker(f)
    key_light_data(lights["key"],f,140*warm*flk*flare)
    key_light_data(lights["fill"],f,70*warm*(.6+.4*flk)*(1+.4*bump(f,78,16)))
    key_light_data(lights["mural"],f,450*warm*(.55+.45*flk)*(1+.6*bump(f,78,14))+(1-warm)*tr([(298,0),(340,34),(540,38),(590,55),(640,95),(720,92)],f))
    key_light_data(lights["plinth"],f,warm*(24+10*flk)+(1-warm)*tr([(298,0),(340,12),(540,10),(600,10),(640,13),(720,13)],f))
    eml=lights["embers"]; eml.location=head+Vector((0,-.02,.07)); eml.keyframe_insert("location",frame=f)
    if 298<=f<=389:
        ph=(f-298)/91.0; pulse=.55+.45*math.sin(TAU*(f-298)/9.5)*(.6+.4*math.sin(TAU*(f-298)/23.0)); decay=(1-smoothstep(ph))**.8; ee=46*pulse*decay
    else: ee=0.0
    key_light_data(eml,f,ee)
    cool=smoothstep((f-272)/24.0); rb=tr([(1,0),(272,.30),(298,.88),(306,1.0),(330,1.08),(360,1.12),(540,1.14),(576,1.02),(640,1.05),(720,1.05)],f)
    key_light_data(lights["rimA"],f,1500*cool*rb); key_light_data(lights["rimB"],f,1400*cool*rb)
    key_light_data(lights["sky"],f,tr([(1,0),(286,0),(294,15),(298,28),(306,40),(330,45),(360,55),(540,90),(576,110),(605,190),(640,320),(668,390),(700,370),(720,370)],f))
    key_light_data(lights["skyfill"],f,tr([(1,0),(276,0),(280,60),(286,100),(290,130),(298,170),(306,175),(330,155),(360,130),(392,110),(540,135),(590,170),(640,160),(700,158),(720,155)],f))
    key_light_data(lights["muralcool"],f,tr([(1,0),(286,0),(294,30),(298,60),(306,90),(330,100),(345,105),(540,115),(590,115),(640,140),(720,135)],f))
    O.bake_visibility(f,ctx)

def animate_all(ctx):
    A=ctx["A"]; B=ctx["B"]; jar=ctx["jar"]; torch=ctx["torch"]; brush=ctx["brush"]; rigA=A["rig"]; rigB=B["rig"]; lights=ctx["lights"]; cams=ctx["cameras"]
    sideAL=O.side_pose_world(rigA,"L"); sideAR=O.side_pose_world(rigA,"R"); sideBL=O.side_pose_world(rigB,"L"); sideBR=O.side_pose_world(rigB,"R")
    # Saturated cold blue replaces the amber lamps after the torch dies.
    lights["rimA"].data.color=O.srgb("#4B8DFF")[:3]; lights["rimB"].data.color=O.srgb("#4AA0FF")[:3]
    lights["sky"].data.color=O.srgb("#8BC8FF")[:3]; lights["skyfill"].data.color=O.srgb("#4E9DFF")[:3]
    lights["muralcool"].data.color=O.srgb("#4B91FF")[:3]
    u=Vector((-.5,-.8660254,0)); prev_bq=None
    for f in range(1,721):
        jl=jar_l_at(f); jar.location=jl; jar.keyframe_insert("location",frame=f)
        # B left: steadies jar shoulder, releases through dark, then rises to cradle the lower body
        if f<=358:
            bL=O.b_left_shoulder(rigB,jl,f); fl=2.0*math.sin((f-1)*.06); cbL=O.curl("shoulder_grip",index=(fl,fl,fl*.5),middle=(fl,fl,fl*.5))
        elif f<=372:
            s=smoothstep((f-358)/14.0); bL=lerp_frame(O.b_left_shoulder(rigB,jl,358),sideBL,s); cbL=curl_blend(CURL["shoulder_grip"],CURL["relax"],s)
        elif f<526:
            s=smoothstep((f-510)/16.0); bL=lerp_frame(sideBL,O.b_left_lower(rigB,jl,f),s); cbL=curl_blend(CURL["relax"],CURL["shoulder_grip"],s)
        else:
            bL=O.b_left_lower(rigB,jl,f); cbL=curl_blend(CURL["shoulder_grip"],CURL["cup"],smoothstep((f-620)/60.0)*.6)
        # Provisional torso pose (no records/logs) to resolve spine_03's actual frame this frame.
        mr=rigB.max_reach; cl=rigB.clamps; rl=rigB.reach_log; pq=rigB._prevq
        rigB.max_reach={'L':-1.0,'R':-1.0}; rigB.clamps=0; rigB.reach_log=[]; rigB._prevq={}
        rigB.pose_dict(poseB(rigB,f,bL,sideBR,cbL,CURL["relax"]),frame=f,record=False)
        rigB.max_reach=mr; rigB.clamps=cl; rigB.reach_log=rl; rigB._prevq=pq
        # The brush mesh follows the real grip/pocket path computed from that posed body.
        mb=brush_matrix(f,jl,rigB); broot=brush["root"]
        broot.location=mb.to_translation(); broot.rotation_mode="QUATERNION"
        bq=mb.to_quaternion()
        if prev_bq is not None and prev_bq.dot(bq)<0: bq.negate()
        prev_bq=bq.copy(); broot.rotation_quaternion=bq
        broot.keyframe_insert("location",frame=f); broot.keyframe_insert("rotation_quaternion",frame=f)
        # B right: stroke (1-90), carry in hand (through 389, pocket insertion 361-389, release 390-392),
        # then free hand steadies the jar rim, covers A's hand, and rolls to the neck.
        if f<=389:
            bR=O.b_right_from_brush(mb,rigB,f); cbR=CURL["brush"]
        else:
            touch=O.b_right_shoulder_touch(rigB,jl,452)
            if f<=412:
                gEnd=O.b_right_from_brush(brush_matrix(389,jl,rigB),rigB,f); s=smoothstep((f-389)/23.0)
                bR=lerp_frame(gEnd,touch,s); cbR=curl_blend(CURL["brush"],CURL["shoulder_grip"],s)
            elif f<=430:
                bR=touch; cbR=O.curl("shoulder_grip",index=(1.2,1.2,.6),middle=(1.2,1.2,.6))
            elif f<=452:
                cov,pr=cover_target(jl,f); s=smoothstep((f-430)/22.0); bR=lerp_frame(touch,cov,s); cbR=curl_blend(CURL["shoulder_grip"],CURL["cover"],s)
            elif f<=618:
                cov,pr=cover_target(jl,f); bR=cov; cbR=curl_cover_pressed(pr)
            elif f<=648:
                cov,pr=cover_target(jl,f); neckF=O.b_right_neck(rigB,jl,f); s=smoothstep((f-619)/29.0); bR=lerp_frame(cov,neckF,s); cbR=curl_blend(CURL["cover"],CURL["neck_grip"],s)
            else:
                bR=O.b_right_neck(rigB,jl,f); cbR=CURL["neck_grip"]
        rigB.pose_dict(poseB(rigB,f,bL,bR,cbL,cbR),frame=f,record=True)
        # A left: guard-glide around flame, snuff beat, blind search, discovery, release to B shoulder
        if f<=185: aL=sideAL; caL=CURL["relax"]
        elif f<=315:
            hv=O.hover_frame_A(rigA,torch_state,f); s_in=smoothstep((f-186)/25.0); s_out=smoothstep((f-298)/17.0); s=s_in*(1-s_out)
            if s_in<=0: aL=sideAL
            elif s_in>=1 and s_out<=0: aL=hv
            else: aL=lerp_frame(sideAL,hv,s_in) if s_out<=0 else lerp_frame(hv,sideAL,s_out)
            if s>=.999:
                spread=smoothstep((f-258)/22.0); caL=curl_blend(O.CURL_GUARD,O.CURL_GUARD_SPREAD,spread*(1-smoothstep((f-285)/14.0)))
            else: caL=curl_blend(CURL["relax"],O.CURL_GUARD,s_in*(1-s_out))
        elif f<=392: aL=sideAL; caL=CURL["relax"]
        elif f<=422:
            base421=O.a_left_belly(rigA,jl,480); approach=(base421[0]+u*.035,base421[1],base421[2])
            keys=[(393,sideAL),(402,rframe(Vector((-.17,-.105,1.035)),Vector((.22,-.38,.895)),Vector((.18,.38,.905)))),(412,rframe(Vector((-.145,-.20,1.10)),Vector((.28,-.22,.935)),Vector((.30,.42,.855)))),(419,approach),(422,base421)]
            aL=path_frames(keys,f); caL=curl_blend(CURL["probing"],O.CURL_BELLY,smoothstep((f-414)/8.0))
        elif f<=630:
            aL=O.a_left_belly(rigA,jl,f if f<=471 else 480); base=curl_blend(O.CURL_BELLY,CURL["cup"],smoothstep((f-576)/45.0)*.45)
            if 423<=f<=471:
                wk=3.0*math.sin(TAU*(f-423)/24.0); caL={fn:(base[fn][0]+wk*.4,base[fn][1]+wk*.6,base[fn][2]+wk*.4) for fn in FINGER_NAMES}
            else: caL=base
        else:
            start=O.a_left_belly(rigA,jl,480); R1=rframe(start[0]+u*.024,start[1],start[2]); lift=rframe(Vector((-.015,-.085,1.335)),Vector((.72,.20,-.52)),Vector((-.10,.35,-.93)))
            keys=[(631,start),(637,R1),(654,lift),(666,lerp_frame(lift,comfort_frame(.006),.55)),(676,comfort_frame(.003)),(684,comfort_frame(-.0006)),(694,comfort_frame(.0003)),(720,comfort_frame(.0004))]
            aL=path_frames(keys,f); caL=curl_blend(curl_blend(O.CURL_BELLY,CURL["cup"],.27),O.CURL_SHOULDER_REST,smoothstep((f-631)/24.0))
        # A right: torch grip follows real root through laying-down; release to open relaxed side
        if f<=392:
            aR=a_torch_frame(rigA,f); caR=curl_blend(CURL["torch"],CURL["probing"],smoothstep((f-388)/4.0))
        elif f<=418:
            s=smoothstep((f-392)/26.0); aR=lerp_frame(a_torch_frame(rigA,392),sideAR,s); caR=curl_blend(CURL["probing"],CURL["relax"],s)
        else: aR=sideAR; caR=CURL["relax"]
        rigA.pose_dict(poseA(rigA,f,aL,aR,caL,caR),frame=f,record=True)
        stage(f,ctx,lights)
        for which,cam in cams.items():
            if not cam["range"][0]<=f<=cam["range"][1]: continue
            pos,tgt=cam_state(which,f); cam["obj"].location=pos; cam["obj"].rotation_mode="QUATERNION"; cam["obj"].rotation_quaternion=(tgt-pos).to_track_quat("-Z","Y"); cam["obj"].keyframe_insert("location",frame=f); cam["obj"].keyframe_insert("rotation_quaternion",frame=f)
    for rig,nm in ((rigA,"ACT_CHR_A_RIG"),(rigB,"ACT_CHR_B_RIG")): rig.write_action(nm)
    print("REACH A max L/R:",rigA.max_reach,"clamps:",rigA.clamps); print("REACH B max L/R:",rigB.max_reach,"clamps:",rigB.clamps)
    for nm,rg in (("A",rigA),("B",rigB)):
        rl=rg.reach_log; print("REACHLOG",nm,"n=",len(rl),"first=",rl[:3],"last=",rl[-3:]); print("REACHWORST",nm,sorted(rl,key=lambda z:-z[2])[:6])
        if rl:
            ss=sorted(set(x[0] for x in rl)); rr=[]
            for ff in ss:
                if not rr or ff>rr[-1][1]+1: rr.append([ff,ff])
                else: rr[-1][1]=ff
            print("REACHLOG frames",nm,rr[:50])
    return {"choreography":"standing rw2","A_max_reach":rigA.max_reach,"A_clamps":rigA.clamps,"B_max_reach":rigB.max_reach,"B_clamps":rigB.clamps,"reach_A_logged_frames":sorted(set(x[0] for x in rigA.reach_log)),"reach_B_logged_frames":sorted(set(x[0] for x in rigB.reach_log))}
