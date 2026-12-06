import swisseph as swe
import datetime as dt
import json, sys
swe.set_sid_mode(swe.SIDM_LAHIRI)
FLAGS=swe.FLG_MOSEPH|swe.FLG_SIDEREAL

def calculate(iso):
    d=dt.datetime.fromisoformat(iso)
    if d.tzinfo is None: raise ValueError('Timezone offset required')
    d=d.astimezone(dt.timezone.utc)
    jd=swe.julday(d.year,d.month,d.day,d.hour+d.minute/60+(d.second+d.microsecond/1e6)/3600)
    def index(j,kind):
        s=swe.calc_ut(j,swe.SUN,FLAGS)[0][0]
        m=swe.calc_ut(j,swe.MOON,FLAGS)[0][0]
        return int((s if kind=='sun' else m if kind=='nakshatra' else (m-s)%360)/(30 if kind=='sun' else 360/27 if kind=='nakshatra' else 12))
    def stamp(j):
        y,m,d,h=swe.revjul(j,swe.GREG_CAL)
        return (dt.datetime(y,m,d,tzinfo=dt.timezone.utc)+dt.timedelta(seconds=round(h*3600))).isoformat()
    out={}
    for kind in ('sun','tithi','nakshatra'):
        v=index(jd,kind)
        def edge(direction):
            a=jd; step=(1 if kind=='sun' else 1/24)*direction
            for _ in range(1000):
                b=a+step
                if index(b,kind)!=v:
                    lo,hi=sorted((a,b))
                    while (hi-lo)*86400>.05:
                        mid=(lo+hi)/2
                        if (index(mid,kind)==v)==(direction>0): lo=mid
                        else: hi=mid
                    return stamp((lo+hi)/2)
                a=b
            raise ValueError('Boundary not found')
        out[kind]={'number':v+1,'start_utc':edge(-1),'end_utc':edge(1)}
    return out
if __name__=='__main__':
    try: print(json.dumps(calculate(sys.argv[1]),indent=2))
    except Exception as e: print(json.dumps({'error':str(e)})); sys.exit(1)
