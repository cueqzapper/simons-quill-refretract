# usage: sample.py doaj.csv retraction_watch.csv out.json   (about 300+ Crossref requests, ~45 minutes)
import csv,json,random,sys,time,urllib.request,urllib.parse,datetime
csv.field_size_limit(10**7)
doaj,rw,out=sys.argv[1:4]
J=[r for r in csv.DictReader(open(doaj,encoding="utf-8-sig")) if r["APC"]=="No" and (r["Journal EISSN (online version)"] or r["Journal ISSN (print version)"])]
print("diamond journals",len(J),flush=True)
random.seed(20261202); S=random.sample(J,300)
res=[]
for i,j in enumerate(S):
    issns=[x for x in (j["Journal EISSN (online version)"],j["Journal ISSN (print version)"]) if x]
    items=[];total=0;err=None
    for issn in issns:
        q=urllib.parse.urlencode({"filter":f"issn:{issn},from-pub-date:2025-01-01,until-pub-date:2025-12-31,type:journal-article","rows":60,"select":"DOI,reference,published"})
        for attempt in range(3):
            try:
                m=json.load(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works?"+q,headers={"User-Agent":"refcheck-sample"}),timeout=60))["message"]
                items=m["items"];total=m["total-results"];err=None;break
            except Exception as e:
                err=str(e);time.sleep(5)
        time.sleep(0.4)
        if total: break
    res.append({"title":j["Journal title"],"issn":issns,"country":j["Country of publisher"],"total2025":total,"error":err,"items":items})
    if i%50==0: print(i,flush=True)
json.dump(res,open(out,"w"))
print("done",flush=True)
