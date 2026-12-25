"""the computer's first screen, composed for itself: 1440 x 900, everything 1.3 times as large as on the phone"""
from beach import *
def area(x,y,r):
    if x<320: return y>186                                                  # where the last tide went over them
    if y-r<30 or y+r>636 or x-r<575: return False
    if x-r<800 and y+r>292: return False                                    # the sheet and the still sand round it
    if x-r<660 and y+r>232: return False
    if x-r<925 and y+r>512: return False                                    # the rolled plan
    return True
area.box=(575,1098,30,636)
V=dict(w=1440/1.3,h=900/1.3,u=1.3,name=(50,112,76),line=(52,148),align='left',linew=480,
    C1=(452,372,131),C2=(652,164,66),C3=(818,150,66),
    tide=[(-40,262),(40,286),(104,330),(166,350),(226,392),(282,410),(332,446),(330,484),(296,520),(276,560),(280,606),(310,650),(340,720)],
    lines=(70,250),still=[(300,100,290,62),(712,452,130,120)],over_at=((30,300),(196,322)),area=area,abox=(575,1098,30,636),sizes=(27,16,16,8,14),gap=11,seed=9,
    nora=((408,574),(.32,-.95)),foot=(396,499),lean=(.985,-.17),lantern=(560,548),rake=((581,397),(646,612)),reach=420,
    sheet=(718,398),plan=(812,590),gull=(128,500,-28),birds=[(98,304,-160),(146,326,-120),(196,354,-172)],
    trail=[(816,222),(790,262),(744,264),(708,238)],trail2=[(616,228),(590,254),(566,280)],
    wrack=[(bladderwrack,(500,604,-20,1.4,3)),(mussel,(474,566,20,1.)),(cockle,(470,618,10,1.)),(razor,(610,630,-14,1.05)),(bladderwrack,(690,556,170,1.2,5)),(cockle,(664,528,-30,1.)),(bladderwrack,(60,226,-20,1.2,7)),(cockle,(340,232,10,.9)),(mussel,(420,216,-30,.9)),(razor,(560,30,62,1.))])
