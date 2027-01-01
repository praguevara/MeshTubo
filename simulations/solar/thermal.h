/* Backward Euler for a local wall section and an internal component.
   Input U already includes the wall resistance, air and longwave exchange.
   q represents absorbed sunlight per square metre of external wall. */
struct zone {double wall,part;};
static inline void step_zone(struct zone *z,double area,double capacity,double k,double u,
                             double ta,double q,double power){
    double cw=area*2400./60.,ci=capacity/60.,a=cw+k+u*area,d=ci+k;
    double b=cw*z->wall+area*(q+u*ta),f=ci*z->part+power;
    double det=a*d-k*k;
    z->wall=(d*b+k*f)/det;
    z->part=(a*f+k*b)/det;
}
