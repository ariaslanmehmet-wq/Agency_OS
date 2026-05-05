"""
Agency OS V3.0 — Dashboard (Yeniden Yazıldı)
=============================================
Conversation state + Intent classifier + İş akışı state machine
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import traceback
import json
from fastapi import FastAPI, Request, Form, BackgroundTasks, Depends, HTTPException, status
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

from crm.crm_manager import CRMManager
from skills.finance_ops import FinanceOps
from core.orchestrator import Orchestrator
from core.task_manager import TaskManager
from dashboard.auth import (
    verify_password, get_password_hash, create_access_token, 
    get_current_user, ADMIN_USERNAME, ADMIN_PASSWORD_HASH,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

app = FastAPI(title="Agency OS Dashboard")
templates = Jinja2Templates(directory="dashboard/templates")

crm = CRMManager()
orch = Orchestrator()
ceo = orch.ceo
task_manager = TaskManager()

# ─── Şehir koordinatları ────────────────────────────
CITY_COORDS = {
    "bandırma": [40.3522, 27.9767],
    "bandirma":  [40.3522, 27.9767],
    "balıkesir": [39.6484, 27.8826],
    "balikesir": [39.6484, 27.8826],
    "izmir":     [38.4237, 27.1428],
    "istanbul":  [41.0082, 28.9784],
    "ankara":    [39.9334, 32.8597],
    "bursa":     [40.1885, 29.0610],
    "antalya":   [36.8969, 30.7133],
}

# ─── Sektörler ──────────────────────────────────────
SECTORS = {
    "veteriner": ["veteriner", "vet", "hayvan", "pati"],
    "diş":       ["diş", "dişçi", "dental", "ortodonti"],
    "restoran":  ["restoran", "cafe", "yemek", "lokanta", "kafeterya"],
    "avukat":    ["avukat", "hukuk", "lawyer", "baro"],
    "muhasebe":  ["muhasebe", "muhasebeci", "mali müşavir", "smmm"],
    "güzellik":  ["güzellik", "kuaför", "berber", "estetik", "güzellik salonu"],
    "inşaat":    ["inşaat", "yapı", "müteahhit", "tadilat"],
    "eczane":    ["eczane", "eczacı", "ilaç"],
    "eğitim":    ["okul", "dershane", "kurs", "eğitim", "öğretmen"],
    "sağlık":    ["hastane", "klinik", "doktor", "sağlık", "tıp"],
}

# ─── Conversation State ─────────────────────────────
# Her session için bağlam burada tutulur
conversation_state = {
    "location": None,          # Çalışılan şehir
    "sector": None,            # Çalışılan sektör
    "stage": "IDLE",           # IDLE → SECTOR_NEEDED → SCANNING → LEADS_FOUND → DEAL_STARTED → AWAITING_APPROVAL → DONE
    "last_leads": [],          # Son bulunan lead'ler
    "active_deal_id": None,    # Aktif deal
    "active_lead_id": None,    # Aktif lead
    "pending_email": None,     # Onay bekleyen e-posta
    "history": [],             # Konuşma geçmişi (son 6 mesaj)
}

def _normalize(text: str) -> str:
    return text.lower().replace("ı","i").replace("ü","u").replace("ö","o").replace("ş","s").replace("ç","c").replace("ğ","g")

def _detect_city(text: str) -> str | None:
    norm = _normalize(text)
    for city, coords in CITY_COORDS.items():
        if city in norm:
            return city
    return None

def _detect_sector(text: str) -> str | None:
    norm = _normalize(text)
    for sector, keywords in SECTORS.items():
        if any(k in norm for k in keywords):
            return sector
    return None

def _get_leads_text() -> str:
    leads = crm.get_all_leads(limit=20)
    if not leads:
        return "Henüz kayıtlı lead yok."
    lines = []
    for l in leads:
        lines.append(
            f"#{l['id']} {l['business_name']} | {l.get('location','?')} | "
            f"Tel: {l.get('phone','yok')} | E-posta: {l.get('email','yok')} | "
            f"Puan: {l.get('potential_score',0)}"
        )
    return "\n".join(lines)

def _classify_intent(message: str, state: dict) -> str:
    """
    Mesajın niyetini sınıflandırır.
    Döndürülen değerler:
      SCAN       - Tarama başlat
      LIST       - Mevcut lead/müşteri listesi iste
      DEAL       - Belirli bir müşteriyle görüşme başlat
      APPROVE    - Onay ver (evet/tamam)
      REJECT     - Reddet (hayır/iptal)
      STATUS     - Durum sor
      GENERAL    - Genel sohbet
    """
    norm = _normalize(message)

    # Onay/red
    if any(k in norm for k in ["evet", "tamam", "onayl", "gonder", "gönder", "olur", "kabul"]):
        if state["stage"] == "AWAITING_APPROVAL":
            return "APPROVE"
    if any(k in norm for k in ["hayir", "hayır", "iptal", "vazgec", "reddet"]):
        return "REJECT"

    # Durum
    if any(k in norm for k in ["ne durumda", "durum nedir", "ne oldu", "ne yaptin", "ne yapıldı", "rapor"]):
        return "STATUS"

    # Liste
    if any(k in norm for k in ["listele", "goster", "göster", "hangi", "kimler", "müşteriler", "musteriler", "leadler", "bilgi ver", "hakkinda", "hakkında"]):
        return "LIST"

    # Deal başlatma
    if any(k in norm for k in ["gorushme", "görüşme", "iletisim", "iletişim", "yazisma", "yazışma", "mail gonder", "e-posta gonder", "baslat", "başlat", "teklif"]):
        return "DEAL"

    # Tarama
    if any(k in norm for k in ["ara", "tara", "bul", "araştır", "arastir", "fırsat", "firsat", "odaklanalim", "odaklanalım", "incele", "keşfet", "kesfet"]):
        return "SCAN"

    return "GENERAL"

def _call_llm(prompt: str) -> str:
    try:
        result = ceo.agent.llm.call(prompt)
        return result if result else "Yanıt alınamadı."
    except Exception as e:
        return f"Sistem hatası: {str(e)}"

def _build_context_prompt(message: str, state: dict, extra: str = "") -> str:
    stats = crm.get_stats()
    history_text = "\n".join([f"{h['role']}: {h['content']}" for h in state["history"][-6:]])

    return f"""Sen Jarvis'sin, bir yapay zeka ajansının CEO'su ve stratejistsisin.

MEVCUT DURUM:
- Çalışılan Şehir: {state['location'] or 'Belirsiz'}
- Çalışılan Sektör: {state['sector'] or 'Belirsiz'}
- İş Akışı Aşaması: {state['stage']}
- Toplam Lead: {stats['total_leads']} | Deal: {stats['total_deals']} | Gelir: ₺{stats['total_revenue']:,.0f}

{extra}

SON KONUŞMA:
{history_text}

KULLANICI: {message}

Türkçe, kısa ve net yanıt ver. Saçma jargon kullanma. Gerçek verilere dayan."""


# ─── API Endpoint'leri ───────────────────────────────

@app.get("/")
async def index(request: Request):
    try:
        stats = crm.get_stats()
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"stats": stats, "env": "PROD", "version": "V3.0"}
        )
    except Exception as e:
        traceback.print_exc()
        return JSONResponse(content={"error": str(e)}, status_code=500)

@app.post("/api/login")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username != ADMIN_USERNAME or not verify_password(form_data.password, ADMIN_PASSWORD_HASH):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Hatalı kullanıcı adı veya şifre",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": ADMIN_USERNAME}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/tasks/{task_id}")
async def get_task_status(task_id: str, current_user: str = Depends(get_current_user)):
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Görev bulunamadı")
    return JSONResponse(content=jsonable_encoder(task))

@app.get("/api/leads")
async def get_leads(current_user: str = Depends(get_current_user)):
    leads = crm.get_all_leads(limit=20)
    return JSONResponse(content=leads)

@app.get("/api/deals")
async def get_deals(current_user: str = Depends(get_current_user)):
    deals = crm.get_all_deals()
    categorized = {
        "accepted": [d for d in deals if d["stage"] in ["converted", "delivered"]],
        "ongoing":  [d for d in deals if d["stage"] in ["contacted", "responded", "meeting", "proposal", "negotiation", "new"]],
        "failed":   [d for d in deals if d["stage"] == "lost"]
    }
    return JSONResponse(content=categorized)

@app.get("/api/agents")
async def get_agents(current_user: str = Depends(get_current_user)):
    agents = orch.registry.list_agents()
    agent_data = []
    for name in agents:
        meta = orch.registry.get_metadata(name)
        agent_data.append({
            "name": name.upper(),
            "role": meta.get("description", "Agent"),
            "status": "WORKING" if conversation_state["stage"] not in ["IDLE"] else "IDLE",
            "icon": {"ceo":"🎩","scout":"🔍","sales":"📞","engineer":"⚙️"}.get(name, "🤖")
        })
    return JSONResponse(content=agent_data)

@app.get("/api/finance")
async def get_finance(current_user: str = Depends(get_current_user)):
    costs = FinanceOps.get_project_costs(0)
    return JSONResponse(content={"total_api_cost": costs})

@app.get("/api/reports")
async def get_reports(current_user: str = Depends(get_current_user)):
    deals = crm.get_all_deals()
    reports = []
    for d in deals:
        costs = FinanceOps.get_project_costs(d["id"])
        profit = d["deal_value"] - (costs * 34)
        interactions = crm.get_interactions(d["lead_id"], limit=5)
        actions = [i["subject"] for i in interactions if i["agent_name"] != "user"]
        reports.append({
            "id": d["id"],
            "business_name": d["business_name"],
            "requirements": d["description"] or f"{d['project_type']} geliştirme talebi.",
            "actions": actions or ["Süreç başlatıldı."],
            "cost": f"₺{int(costs * 34):,}",
            "offer": f"₺{int(d['deal_value']):,}",
            "profit": f"₺{int(profit):,}",
            "status": d["stage"]
        })
    return JSONResponse(content=reports)

@app.post("/api/chat")
async def chat(message: str = Form(...), background_tasks: BackgroundTasks = BackgroundTasks(), current_user: str = Depends(get_current_user)):
    global conversation_state

    msg_lower = message.lower()
    intent = _classify_intent(message, conversation_state)

    # Konuşma geçmişine ekle
    conversation_state["history"].append({"role": "USER", "content": message})

    # Şehir ve sektörü güncelle (her mesajda kontrol et)
    detected_city = _detect_city(message)
    detected_sector = _detect_sector(message)
    if detected_city:
        conversation_state["location"] = detected_city
    if detected_sector:
        conversation_state["sector"] = detected_sector

    response_text = ""
    intent_out = "chat"
    coords_out = None
    location_out = ""

    # ══════════════════════════════════════════════
    # INTENT: SCAN — Tarama başlat
    # ══════════════════════════════════════════════
    if intent == "SCAN":
        city = conversation_state["location"]
        sector = conversation_state["sector"]

        # Şehir tespit edildiyse koordinatları set et
        if city and city in CITY_COORDS:
            coords_out = CITY_COORDS[city]
            location_out = city
            intent_out = "scan"

        # Sektör eksikse sor
        if not sector:
            conversation_state["stage"] = "SECTOR_NEEDED"
            response_text = (
                f"{'**' + city.title() + '**' if city else 'Bu bölge'} için tarama başlatmak istiyorum. "
                f"Hangi sektörde iş fırsatları arıyoruz? "
                f"(Örnek: veteriner, diş kliniği, restoran, muhasebe...)"
            )
        elif not city:
            response_text = "Hangi şehir veya ilçede arama yapalım?"
        else:
            # Her şey hazır — taramayı başlat
            task_id = task_manager.create_task("SCAN")
            conversation_state["stage"] = "SCANNING"
            background_tasks.add_task(_run_scan_and_update, task_id, sector, city)
            response_text = (
                f"✅ **{city.title()}** bölgesinde **{sector}** sektörü taranıyor. "
                f"Scout sahaya çıktı, sonuçlar hazır olunca bildireceğim."
            )
            intent_out = "scan"
            coords_out = CITY_COORDS.get(city)
            return JSONResponse(content={
                "response": response_text,
                "intent": intent_out,
                "location": city,
                "coords": coords_out,
                "task_id": task_id,
                "state": {
                    "stage": conversation_state["stage"],
                    "city": conversation_state["location"],
                    "sector": conversation_state["sector"],
                }
            })

    # ══════════════════════════════════════════════
    # INTENT: LIST — Lead/müşteri listele
    # ══════════════════════════════════════════════
    elif intent == "LIST":
        leads_text = _get_leads_text()
        extra = f"MEVCUT LEAD'LER:\n{leads_text}"
        prompt = _build_context_prompt(message, conversation_state, extra)
        response_text = _call_llm(prompt)

    # ══════════════════════════════════════════════
    # INTENT: DEAL — Müşteriyle görüşme başlat
    # ══════════════════════════════════════════════
    elif intent == "DEAL":
        leads = crm.get_all_leads(limit=20)
        leads_text = _get_leads_text()

        # Hangi müşteriyi kastettiğini bul
        target_lead = None
        for lead in leads:
            if lead["business_name"].lower() in msg_lower or str(lead["id"]) in message:
                target_lead = lead
                break

        if target_lead:
            conversation_state["active_lead_id"] = target_lead["id"]
            conversation_state["stage"] = "DEAL_STARTED"

            # E-posta taslağı hazırla
            email = crm.get_primary_email(target_lead["id"])
            if not email:
                response_text = (
                    f"**{target_lead['business_name']}** için e-posta adresi bulunamadı. "
                    f"CRM'de kayıtlı e-posta yok. Telefon ile iletişim kurmak ister misiniz?"
                )
            else:
                # Taslak oluştur
                draft_prompt = f"""
Aşağıdaki işletmeye göndermek için kısa, profesyonel bir satış e-postası taslağı yaz.

İşletme: {target_lead['business_name']}
Sektör: {target_lead.get('sector', '?')}
Lokasyon: {target_lead.get('location', '?')}
Alıcı E-posta: {email}

Kurallar:
- Konu satırı: maks 8 kelime
- İçerik: 3-4 cümle, değer önerisi net
- CTA: demo veya kısa görüşme teklifi
- Türkçe, samimi ama profesyonel

Sadece e-posta metnini yaz (Konu: ... ile başla).
"""
                draft = _call_llm(draft_prompt)
                conversation_state["pending_email"] = {
                    "lead_id": target_lead["id"],
                    "to": email,
                    "draft": draft
                }
                conversation_state["stage"] = "AWAITING_APPROVAL"
                response_text = (
                    f"**{target_lead['business_name']}** için e-posta taslağı hazırladım:\n\n"
                    f"📧 **Alıcı:** {email}\n\n"
                    f"{draft}\n\n"
                    f"---\n"
                    f"**Göndermemi onaylıyor musunuz?** (Evet / Hayır)"
                )
        else:
            # Hangi müşteri olduğu belirsiz — listele
            extra = f"MEVCUT LEAD'LER:\n{leads_text}"
            prompt = _build_context_prompt(
                message + "\n\nKullanıcı bir müşteriyle görüşme başlatmak istiyor. "
                "Hangi müşteriyi kastettiğini anlamak için lead listesini göster ve sor.",
                conversation_state, extra
            )
            response_text = _call_llm(prompt)

    # ══════════════════════════════════════════════
    # INTENT: APPROVE — E-posta gönder
    # ══════════════════════════════════════════════
    elif intent == "APPROVE":
        pending = conversation_state.get("pending_email")
        if pending:
            task_id = task_manager.create_task("OUTREACH")
            conversation_state["stage"] = "SENDING"
            background_tasks.add_task(_send_email_and_update, task_id, pending)
            response_text = (
                f"✅ Onaylandı! **{crm.get_lead(pending['lead_id'])['business_name']}** "
                f"adresine e-posta gönderiliyor... CRM'e kaydedilecek."
            )
            conversation_state["pending_email"] = None
            conversation_state["stage"] = "DEAL_STARTED"
            return JSONResponse(content={
                "response": response_text,
                "intent": "approve",
                "task_id": task_id,
                "state": {
                    "stage": conversation_state["stage"],
                    "city": conversation_state["location"],
                    "sector": conversation_state["sector"],
                }
            })
        else:
            response_text = "Onaylanacak bekleyen bir işlem yok."

    # ══════════════════════════════════════════════
    # INTENT: REJECT — İptal et
    # ══════════════════════════════════════════════
    elif intent == "REJECT":
        conversation_state["pending_email"] = None
        conversation_state["stage"] = "LEADS_FOUND" if conversation_state["last_leads"] else "IDLE"
        response_text = "Anlaşıldı, iptal edildi. Başka bir şey yapmamı ister misiniz?"

    # ══════════════════════════════════════════════
    # INTENT: STATUS — Durum raporu
    # ══════════════════════════════════════════════
    elif intent == "STATUS":
        leads_text = _get_leads_text()
        extra = f"MEVCUT LEAD'LER:\n{leads_text}"
        prompt = _build_context_prompt(message, conversation_state, extra)
        response_text = _call_llm(prompt)

    # ══════════════════════════════════════════════
    # INTENT: GENERAL — Genel sohbet
    # ══════════════════════════════════════════════
    else:
        leads_text = _get_leads_text()
        extra = f"MEVCUT LEAD'LER:\n{leads_text}"
        prompt = _build_context_prompt(message, conversation_state, extra)
        response_text = _call_llm(prompt)

    # Yanıtı geçmişe ekle
    conversation_state["history"].append({"role": "JARVIS", "content": response_text[:200]})

    # Koordinat güncelle
    if not coords_out and conversation_state["location"]:
        city = conversation_state["location"]
        if city in CITY_COORDS:
            coords_out = CITY_COORDS[city]
            location_out = city

    return JSONResponse(content={
        "response": response_text,
        "intent": intent_out,
        "location": location_out,
        "coords": coords_out,
        "state": {
            "stage": conversation_state["stage"],
            "city": conversation_state["location"],
            "sector": conversation_state["sector"],
        }
    })


# ─── Arka plan görevleri ────────────────────────────

def _run_scan_and_update(task_id: str, sector: str, location: str):
    """Arka planda Scout'u çalıştırır, state'i günceller."""
    global conversation_state
    task_manager.update_task(task_id, "RUNNING")
    try:
        result = orch.run_scan(sector, location)
        leads = crm.get_all_leads(limit=20)
        conversation_state["last_leads"] = leads
        conversation_state["stage"] = "LEADS_FOUND"
        task_manager.update_task(task_id, "COMPLETED", {"leads_found": len(leads)})
        print(f"✅ Tarama tamamlandı: {sector}/{location} — {len(leads)} lead")
    except Exception as e:
        conversation_state["stage"] = "IDLE"
        task_manager.update_task(task_id, "FAILED", {"error": str(e)})
        print(f"❌ Tarama hatası: {e}")

def _send_email_and_update(task_id: str, pending: dict):
    """Arka planda e-posta gönderir, CRM'e kaydeder."""
    task_manager.update_task(task_id, "RUNNING")
    try:
        result = orch.run_outreach(pending["lead_id"])
        task_manager.update_task(task_id, "COMPLETED", {"status": "success"})
        print(f"✅ E-posta gönderildi: Lead #{pending['lead_id']}")
    except Exception as e:
        task_manager.update_task(task_id, "FAILED", {"error": str(e)})
        print(f"❌ E-posta hatası: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)