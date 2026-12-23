from mk import *
G=('finish_gate_track',0,64,0,0); RL=('finish_ribbon_long',0,64,0,0)
five=[(w,x,62.6,0) for w,x in zip(('mellow','nubi','tali','moko','pipo'),(-8.8,-4.4,0,4.4,8.8))]
back=[(w,x,56.0,0) for w,x in zip(('mellow','nubi','tali','moko','pipo'),(-8.8,-4.4,0,4.4,8.8))]
sx,sy=18.0,30.0
T=[L('gate_front5',0,64,5.2,0,6,31,props=[G],actors=five),
 L('gate_34',0,64,5.0,38,12,36,props=[G],actors=five),
 L('gate_runners',0,60,4.5,180,4,30,props=[G],actors=back),
 L('gate_wide',0,56,4.0,-125,16,62,props=[G],actors=five),
 L('gate_tali_jump',0,64,5.5,20,4,15,props=[G],actors=[('tali',0,64,0,2.0),('nubi',4.4,63.5,0)]),
 L('post_west_top',-13.0,65.5,0.5,90,55,11,props=[G]),
 L('post_east_low',13.0,65.0,2.0,-150,10,12,props=[G],actors=[('pipo',8.25,63.0,0)]),
 L('simple_front5',0,64,5.2,0,6,31,props=[RL],actors=five),
 L('simple_runners',0,60,4.5,180,4,30,props=[RL],actors=back),
 L('simple_wide',0,56,4.0,-125,16,62,props=[RL],actors=five),
 L('swingv_34',sx,sy,5.2,35,10,19,props=[('swing_set_kids_v',sx,sy,0,0)]),
 L('swingv_nubi_front',sx-3.1,sy,4.2,0,6,10,props=[('swing_frame_kids',sx,sy,0,0),('swing_seatv_red_220',sx-3.1,sy,9.9,0)],actors=[('nubi',sx-3.1,sy,0,seated('nubi',1.66))]),
 L('swingv_tali_front',sx-3.1,sy,4.2,0,6,10,props=[('swing_frame_kids',sx,sy,0,0),('swing_seatv_red_180',sx-3.1,sy,9.9,0)],actors=[('tali',sx-3.1,sy,0,seated('tali',1.66))]),
 L('swingv_nubi_34',sx-3.1,sy,4.2,40,10,11,props=[('swing_frame_kids',sx,sy,0,0),('swing_seatv_red_220',sx-3.1,sy,9.9,0)],actors=[('nubi',sx-3.1,sy,0,seated('nubi',1.66))]),
 L('swingOLD_nubi_front',sx-3.1,sy,4.2,0,6,10,props=[('swing_frame_kids',sx,sy,0,0),('swing_seatk_red_220',sx-3.1,sy,9.9,0)],actors=[('nubi',sx-3.1,sy,0,seated('nubi',1.66))]),
 L('swingv_seat_close',sx-3.1,sy,2.6,25,14,5.5,props=[('swing_frame_kids',sx,sy,0,0),('swing_seatv_red_190',sx-3.1,sy,9.9,0)]),
]
def sp(w,x,y,z=0.0):
    st=json.loads(json.dumps(posed(w,{"arms.raise":80}))); st['loc'][2]=z; return (w,x,y,0,st)
four=[sp(w,x,64.0) for w,x in zip(('nubi','tali','moko','pipo'),(-8.25,-2.75,2.75,8.25))]
T+=[L('top_lanes_posts',0,65.5,0,0,88,34,props=[G],actors=four),
 L('front_four_arms',0,64,5.2,0,6,33,props=[G],actors=four),
 L('tali_and_mellow_jump',0,64,5.6,0,3,16,props=[G],actors=[sp('tali',-2.75,64.0),('mellow',2.75,64.0,0,2.0)])]
bake('g1','kids_track',T)
