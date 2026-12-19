import json, math
LAT0,LON0=13.9009,100.5380; R=6378137.0
TH=math.radians(290.0)
U=(math.sin(TH),math.cos(TH)); RR=(math.cos(TH),-math.sin(TH))
def en(lat,lon): return ((lon-LON0)*math.pi/180*R*math.cos(LAT0*math.pi/180),(lat-LAT0)*math.pi/180*R)
def xy(lat,lon,O=(0,0)):
    e,n=en(lat,lon); e-=O[0]; n-=O[1]
    return (e*RR[0]+n*RR[1], e*U[0]+n*U[1])
