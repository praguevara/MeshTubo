import numpy as np
def exposure(pos,DNI,DHI,GHI,az,tilt):
    """Sun on the pipe around the board and around the cell, W/m2, with the panel's shadow taken off."""
    el=np.radians(pos.apparent_elevation.values)
    ang=np.radians(pos.azimuth.values-az)
    sun=(el>0)&(DNI>0)
    h=np.cos(el[sun]);u=np.sin(ang[sun]);v=np.cos(ang[sun])
    dx=h*u;dy=h*v;dz=np.sin(el[sun])
    c=np.cos(np.radians(tilt));s=np.sin(np.radians(tilt))
    Y,H=84,130
    denom=s*dy+c*dz
    denom=np.where(abs(denom)<1.e-8,1.e-8,denom)
    # Equal-area integration on the tube silhouette as seen by the sun.
    def local(lo,hi):
        seen=np.zeros_like(h)
        for cross in (np.arange(5)+.5)*6.4-16:
            along=np.sqrt(16**2-cross**2)
            X=u*along+v*cross
            A=v*along-u*cross-Y
            for z in lo+(hi-lo)*(np.arange(7)+.5)/7:
                B=z-H
                r=(6.2-s*A-c*B)/denom
                blocked=(r>0)&(abs(X+r*dx)<68)&(abs(c*(A+r*dy)-s*(B+r*dz))<55)
                seen+=~blocked
        g=(DHI+.2*GHI)/2
        g[sun]+=seen/35*h/np.pi*DNI[sun]
        return g
    return local(105,203),local(29,94)

def ua(speed):
    """Thermal resistance through the pipe wall to the air, m2K/W."""
    Re=.032*speed/1.6e-5; Pr=.71
    Nu=.3+.62*Re**.5*Pr**(1/3)/(1+(.4/Pr)**(2/3))**.25*(1+(Re/282000)**.625)**.8
    h=((Nu*.026/.032)**3+4.**3)**(1/3)
    return 1/(.002/.17+1/(h+5.4))

