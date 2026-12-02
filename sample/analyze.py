# usage: analyze.py retraction_watch.csv sample.json
import csv,json,sys,datetime
csv.field_size_limit(10**7)
rw,sample=sys.argv[1:3]
ret={}
for r in csv.DictReader(open(rw,encoding="utf-8-sig",errors="replace")):
    if r["RetractionNature"]!="Retraction": continue
    d=(r["OriginalPaperDOI"] or "").strip().lower()
    if not d.startswith("10."): continue
    try: dt=datetime.datetime.strptime(r["RetractionDate"].split()[0],"%m/%d/%Y").date()
    except Exception: continue
    ret[d]=min(dt,ret.get(d,dt))
J=json.load(open(sample))
stat=dict(journals=len(J),errors=0,journals_no_crossref_2025=0,journals_with_refs=0,articles=0,refs=0,refs_with_doi=0,articles_flagged=0,journals_flagged=0,hits=0)
hits=[];seen=set()
for j in J:
    if j["error"]: stat["errors"]+=1
    if not j["total2025"]: stat["journals_no_crossref_2025"]+=1
    if j["items"]: stat["journals_with_refs"]+=1
    jf=False
    for a in j["items"]:
        if a["DOI"] in seen: continue
        seen.add(a["DOI"])
        p=a["published"]["date-parts"][0]; pub=datetime.date(p[0],p[1] if len(p)>1 else 12,p[2] if len(p)>2 else 1)
        stat["articles"]+=1; af=False
        for ref in a.get("reference",[]):
            stat["refs"]+=1
            d=ref.get("DOI","").lower()
            if not d: continue
            stat["refs_with_doi"]+=1
            if d in ret and ret[d]<pub-datetime.timedelta(days=180):
                af=jf=True; stat["hits"]+=1; hits.append((j["title"],a["DOI"],d,str(ret[d]),str(pub)))
        stat["articles_flagged"]+=af
    stat["journals_flagged"]+=jf
stat["retracted_dois_in_rw"]=len(ret)
print(json.dumps(stat,indent=1))
for h in hits: print(h)

def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*((p*(1-p)+z*z/(4*n))/n)**.5/d
    return f"{k}/{n} = {100*p:.2f}% (95% Wilson {100*(c-h):.2f}-{100*(c+h):.2f}%)"
withdoi=lambda a:any(r.get("DOI") for r in a.get("reference",[]))
arts={a["DOI"]:a for j in J for a in j["items"]}
nref=sum(1 for a in arts.values() if a.get("reference")); ndoi=sum(map(withdoi,arts.values()))
jd=sum(1 for j in J if any(map(withdoi,j["items"])))
print("articles with deposited references",nref,"with >=1 reference DOI",ndoi)
print("articles flagged",wilson(len({h[1] for h in hits}),ndoi))
print("journals with >=1 reference DOI",jd,"of",len(J))
print("journals flagged",wilson(len({h[0] for h in hits}),jd))
import statistics
v=[j["total2025"] for j in J if j["total2025"]]; print("median 2025 journal articles in Crossref",statistics.median(v),"n",len(v))
print("journals sampled capped at 60 rows:",sum(1 for x in v if x>60))
