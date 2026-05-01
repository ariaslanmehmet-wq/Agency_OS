"""Agency OS V3.0 — Jarvis Dashboard (FastAPI)"""
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pathlib import Path
import re
from crm.crm_manager import CRMManager
from crm.pipeline import PipelineManager
from memory.vector_store import VectorStore

app = FastAPI(title="Agency OS V3.0", version="3.0")

@app.get("/api/stats")
async def get_stats():
    return JSONResponse(CRMManager().get_stats())

@app.get("/api/pipeline")
async def get_pipeline():
    return JSONResponse(CRMManager().get_pipeline_summary())

@app.get("/api/leads")
async def get_leads(sector:str=None, location:str=None, min_score:int=None, limit:int=50):
    return JSONResponse(CRMManager().get_all_leads(sector=sector,location=location,min_score=min_score,limit=limit))

@app.get("/api/leads/{lead_id}")
async def get_lead(lead_id:int):
    crm=CRMManager(); lead=crm.get_lead(lead_id)
    if not lead: return JSONResponse({"error":"Bulunamadı"},status_code=404)
    return JSONResponse({"lead":lead,"contacts":crm.get_contacts(lead_id),"interactions":crm.get_interactions(lead_id,limit=20)})

@app.get("/api/deals")
async def get_deals():
    return JSONResponse(CRMManager().get_all_deals())

@app.get("/api/follow-ups")
async def get_follow_ups():
    p=PipelineManager(); return JSONResponse({"due":p.get_due_follow_ups(),"stale":p.get_stale_deals()})

@app.get("/api/memory")
async def get_memory_stats():
    return JSONResponse(VectorStore().get_stats())

@app.post("/api/scan")
async def run_scan(request:Request):
    data=await request.json(); sector=data.get("sector","veteriner"); location=data.get("location","izmir")
    crm=CRMManager()
    from skills.web_scraper import search_local_business
    results=search_local_business(f"{location} {sector}")
    imported=0
    for biz in results[:10]:
        lid=crm.add_lead(business_name=biz.get("name","Bilinmiyor"),sector=sector,location=location,
            address=biz.get("address",""),website=biz.get("website",""),
            google_rating=biz.get("rating",0),google_reviews=biz.get("reviews",0),
            business_type=biz.get("type",""),source="scout_dashboard")
        if biz.get("phone"): crm.add_contact(lid,phone=biz["phone"])
        crm.calculate_potential_score(lid)
        crm.create_deal(lid,project_type="Mobil Uygulama",deal_value=5000)
        imported+=1
    return JSONResponse({"success":True,"message":f"✅ {location}'da {imported} {sector} bulundu",
        "leads":crm.get_all_leads(sector=sector,location=location,limit=5),"total":imported})

@app.post("/api/outreach")
async def run_outreach(request:Request):
    data=await request.json(); lid=data.get("lead_id"); crm=CRMManager(); pipeline=PipelineManager()
    lead=crm.get_lead(lid)
    if not lead: return JSONResponse({"success":False,"message":"Bulunamadı"},status_code=404)
    crm.log_interaction(lead_id=lid,interaction_type="email",
        subject=f"İş görüşmesi — {lead['business_name']}",
        content=f"{lead['business_name']} için mobil uygulama teklifi",
        agent_name="sales_agent",status="sent")
    deals=[d for d in crm.get_all_deals() if d.get("lead_id")==lid and d.get("stage")=="new"]
    if deals: pipeline.advance_stage(deals[0]["id"],"contacted")
    return JSONResponse({"success":True,"message":f"📞 {lead['business_name']} ile görüşme başlatıldı!"})

@app.post("/api/command")
async def jarvis_command(request:Request):
    data=await request.json(); cmd=data.get("command","").lower().strip()
    if any(w in cmd for w in ["tara","araştır","bul","ara"]):
        location="izmir"; sector="veteriner"
        for c in ["izmir","istanbul","ankara","bandırma","bursa","antalya","konya","adana","mersin","beşiktaş","kadıköy","eskişehir"]:
            if c in cmd: location=c; break
        for k,v in {"veteriner":"veteriner","diş":"diş_kliniği","kuaför":"güzellik_salonu","spor":"spor_salonu","restoran":"restoran","kafe":"kafe","eczane":"eczane","otel":"otel"}.items():
            if k in cmd: sector=v; break
        return JSONResponse({"type":"scan","message":f"🔍 '{location}' → '{sector}' taranıyor...","action":{"sector":sector,"location":location}})
    elif any(w in cmd for w in ["görüşme","outreach","mail","iletişim","temas"]):
        nums=re.findall(r'#?(\d+)',cmd)
        if nums: return JSONResponse({"type":"outreach","message":f"📞 Lead #{nums[0]} ile görüşme başlatılıyor...","action":{"lead_id":int(nums[0])}})
        return JSONResponse({"type":"error","message":"❌ Lead ID belirtin. Örn: '#1 ile görüşme başlat'"})
    elif any(w in cmd for w in ["rapor","durum","özet"]): return JSONResponse({"type":"report","message":"📊 Rapor yükleniyor..."})
    elif any(w in cmd for w in ["günaydın","merhaba","selam"]): return JSONResponse({"type":"greeting","message":"🎩 Günaydın! Bugün ne yapalım?\n\n• 'İzmir veterinerleri tara'\n• '#1 ile görüşme başlat'\n• 'Rapor göster'"})
    return JSONResponse({"type":"help","message":"🎩 Komutlar:\n• '[şehir] [sektör] tara'\n• '#[ID] görüşme başlat'\n• 'Rapor göster'"})

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return HTMLResponse(content=(Path(__file__).parent/"index.html").read_text(encoding="utf-8"))

if __name__=="__main__":
    import uvicorn
    print("\n🖥️  Agency OS V3.0 — Jarvis Komut Merkezi\n   → http://localhost:8000\n")
    uvicorn.run(app,host="0.0.0.0",port=8000)
