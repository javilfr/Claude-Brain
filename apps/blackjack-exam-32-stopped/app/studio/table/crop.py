"""a try of one part:  crop.py <view> <px> <x0> <y0> <x1> <y1> <out>"""
import sys,importlib; sys.path.insert(0,'/tmp/cards/one/make'); V=importlib.import_module(sys.argv[1]); import things as t; import cv2
px,x0,y0,x1,y1=map(float,sys.argv[2:7]); s0=V.shoot if hasattr(V,'shoot') else t.shoot; V.scene(px); r=t.sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/V.E.w,x1/V.E.w,1-y1/V.E.h,1-y0/V.E.h; t.shoot(sys.argv[7],samples=32); t.grade(sys.argv[7])
