from thread import *
from people import figure
s=Sheet(390,300,px=3,seed=2)
s.person(figure('throw', 80, 280, 240, clothes={'coat': '#e0a52e', 'jeans': '#46597a', 'boots': '#3f7d5c', 'beanie': '#c8382e'}, hair='braid', hair_colour='#a5562e', age=9))
s.person(figure('stand', 200, 280, 240, clothes={'jacket': '#3f7d78','trousers':'#6b5a48','shoes':'#5a3a2a'}, hair='bob', build='woman'))
s.person(figure('stroll', 310, 280, 120, clothes={'coat': '#8a3b2c','jeans':'#46597a','boots':'#3a3030'}, hair='short', build='man'))
s.save('../t3.png')
