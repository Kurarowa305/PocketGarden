"""Procedural circulation, parcel subdivision and planting for cottage gardens."""
from math import cos, sin, hypot, pi, copysign
from random import Random

FLOWERS = {'alchemilla','geranium','nepeta','delphinium','foxglove','orlaya','salvia'}

def contour(lawn):
    x,y,a,b,n,angle=lawn
    angle *= pi/180
    for i in range(96):
        t=2*pi*i/96
        u=a*copysign(abs(cos(t))**(2/n),cos(t))
        v=b*copysign(abs(sin(t))**(2/n),sin(t))
        yield x+u*cos(angle)-v*sin(angle), y+u*sin(angle)+v*cos(angle)


def in_lawn(x,y,lawn,margin=0):
    cx,cy,a,b,n,angle=lawn
    angle *= pi/180
    dx,dy=x-cx,y-cy
    return (abs((dx*cos(angle)+dy*sin(angle))/(a+margin))**n +
            abs((-dx*sin(angle)+dy*cos(angle))/(b+margin))**n) < 1


def rounded(path):
    points=[path[0]]
    for i in range(1,len(path)-1):
        a,b,c=path[i-1:i+2]
        left=tuple(.78*v+.22*w for v,w in zip(b,a))
        right=tuple(.78*v+.22*w for v,w in zip(b,c))
        for j in range(9):
            t=j/8
            points.append(tuple((1-t)**2*l+2*t*(1-t)*v+t*t*r for l,v,r in zip(left,b,right)))
    return points+[path[-1]]


def near_segment(x,y,a,b,radius):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return hypot(x-a[0]-t*dx,y-a[1]-t*dy)<radius


