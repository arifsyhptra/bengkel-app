from fastapi import FastAPI, UploadFile, File, Form, Request, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session, sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, Date, Boolean, create_engine, text
import pandas as pd
import pytesseract
from PIL import Image
import io
import os
from datetime import datetime
import numpy as np
# from xgboost import XGBRegressor
# from mlxtend.frequent_patterns import apriori, association_rules

# from utilQA import search_query, answer_question
from db import engine, GOOGLE_CLIENT_ID
from google.oauth2 import id_token
from google.auth.transport import requests

# =====================================================
# KONFIGURASI TESSERACT
# =====================================================
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def run_ocr_bytes(image_bytes):
    """Jalankan OCR dari bytes image"""
    try:
        img = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(img, lang="eng")
        return text
    except Exception as e:
        return f"Error: {e}"

# =====================================================
# DATABASE MODELS
# =====================================================
Base = declarative_base()

class WorkOrder(Base):
    __tablename__ = "work_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    wo_id = Column(String(50))
    chassis = Column(String(50))
    gro_id = Column(Integer)
    mod_id = Column(Integer)
    mgt_id = Column(Integer)
    typ_id = Column(Integer)
    cha_remark = Column(String(255))
    engine = Column(String(50))
    car_id = Column(Integer)
    ref_id = Column(Integer)
    inv_id = Column(Integer)
    date_in = Column(Date)
    date_end = Column(Date)
    date_out = Column(Date)
    date_inv = Column(Date)
    cus_id = Column(Integer)
    km = Column(Integer)
    cus_name = Column(String(100))
    frontman = Column(String(100))
    mechanic = Column(String(100))
    teamleader = Column(String(100))
    finalchecker = Column(String(100))
    remark = Column(String(255))
    stat_cancel = Column(Boolean)

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True, index=True)
    password = Column(String(255))  # Harus di-hash untuk production!
    created_at = Column(Date)

# Create tables
Base.metadata.create_all(bind=engine)

# Session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =====================================================
# SETUP FASTAPI
# =====================================================
app = FastAPI()
app.mount("/static", StaticFiles(directory="data"), name="static")

# =====================================================
# CORS SUPPORT
# =====================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# PYDANTIC MODELS
# =====================================================
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class AskRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default"

class PredictInput(BaseModel):
    jam_operasi: float
    temperature: float
    vibration: float

class PredictOutput(BaseModel):
    status: str
    rekomendasi: str

class GoogleLoginIn(BaseModel):
    id_token: str

class LoginReq(BaseModel):
    cus_name: str
    password: str

# =====================================================
# AUTHENTICATION ENDPOINTS
# =====================================================
@app.post("/api/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """Login endpoint - MOCK implementation"""
    # TODO: Implement proper authentication with password hashing
    # For now, accept any email/password
    if data.email and data.password:
        return {
            'success': True,
            'message': 'Login successful',
            'token': 'mock-jwt-token',
            'user': {
                'id': 1,
                'email': data.email,
                'name': 'User Name'
            }
        }
    else:
        raise HTTPException(status_code=401, detail='Invalid credentials')

@app.post("/api/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """Register endpoint - MOCK implementation"""
    # TODO: Add proper password hashing and user creation
    if data.name and data.email and data.password:
        return {
            'success': True,
            'message': 'Registration successful',
            'user': {
                'id': 1,
                'name': data.name,
                'email': data.email
            }
        }
    else:
        raise HTTPException(status_code=400, detail='Missing required fields')

@app.get("/api/user")
def get_user():
    """Get user profile"""
    # TODO: Add authentication check
    return {
        'success': True,
        'user': {
            'id': 1,
            'name': 'User Name',
            'email': 'user@example.com'
        }
    }

@app.post("/api/logout")
def logout():
    """Logout endpoint"""
    # TODO: Add logout logic (invalidate token)
    return {
        'success': True,
        'message': 'Logged out successfully'
    }

# =====================================================
# GOOGLE AUTH
# =====================================================
@app.post("/auth/google")
def google_login(data: GoogleLoginIn):
    try:
        idinfo = id_token.verify_oauth2_token(
            data.id_token,
            requests.Request(),
            GOOGLE_CLIENT_ID
        )
        
        email = idinfo.get("email")
        
        return {
            "status": "ok",
            "email": email,
            "name": idinfo.get("name"),
            "picture": idinfo.get("picture")
        }
    
    except Exception as e:
        print("GOOGLE LOGIN ERROR:", e)
        raise HTTPException(status_code=401, detail="Token Google tidak valid")

# =====================================================
# QA CHATBOT
# =====================================================
# @app.post("/ask")
# async def ask(payload: AskRequest):
#     return answer_question(
#         payload.question,
#         payload.session_id
#     )

# =====================================================
# PREDIKSI SERVICE MESIN
# =====================================================
@app.post("/predict", response_model=PredictOutput)
async def predict(data: PredictInput):
    score = (data.jam_operasi * 0.4) + (data.temperature * 0.3) + (data.vibration * 0.3)
    
    if score < 50:
        status = "Normal"
        rekomendasi = "Tidak perlu service"
    elif score < 80:
        status = "Warning"
        rekomendasi = "Pertimbangkan service dalam waktu dekat"
    else:
        status = "Critical"
        rekomendasi = "Segera lakukan service!"
    
    return PredictOutput(status=status, rekomendasi=rekomendasi)

# =====================================================
# BASIC ENDPOINTS
# =====================================================
@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/ocr-upload")
async def ocr_upload(file: UploadFile = File(...)):
    image_bytes = await file.read()
    result = run_ocr_bytes(image_bytes)
    
    return {
        "filename": file.filename,
        "text": result
    }

@app.post("/ambil")
async def ambil():
    return {"result": 1 + 1}

# =====================================================
# DIGITAL SIGNATURE
# =====================================================
from spire_utils2 import sign_pdf

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.post("/spire-signature")
async def spire_signature(pdf: UploadFile = File(...)):
    pdf_path = os.path.join(UPLOAD_FOLDER, pdf.filename)
    output_path = os.path.join(UPLOAD_FOLDER, "Signed_output.pdf")
    
    with open(pdf_path, "wb") as f:
        f.write(await pdf.read())
    
    sign_pdf(pdf_path, output_path)
    
    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename="Signed_output.pdf"
    )

@app.post("/spire-signature-berjenjang")
async def spire_signature_berjenjang(
    pdf: UploadFile = File(...),
    signer: str = Form(...)
):
    pdf_path = os.path.join(UPLOAD_FOLDER, pdf.filename)
    
    with open(pdf_path, "wb") as f:
        f.write(await pdf.read())
    
    timestamp = str(int(os.path.getmtime(pdf_path)))
    
    if signer == "manager":
        pfx_path = "cert/manager.pfx"
        signer_name = "Manager"
        signature_name = "SIGN_MANAGER"
        output_name = f"TTD_Manager_{timestamp}.pdf"
    
    elif signer == "supervisor":
        pfx_path = "cert/supervisor.pfx"
        signer_name = "Supervisor"
        signature_name = "SIGN_SUPERVISOR"
        output_name = f"TTD_Supervisor_{timestamp}.pdf"
    
    elif signer == "staff":
        pfx_path = "cert/staff.pfx"
        signer_name = "Staff"
        signature_name = "SIGN_STAFF"
        output_name = f"TTD_Staff_{timestamp}.pdf"
    
    else:
        return {"error": "Signer tidak valid"}
    
    pfx_password = "e-iceblue"
    output_path = os.path.join(UPLOAD_FOLDER, output_name)
    
    sign_pdf(
        input_pdf=pdf_path,
        output_pdf=output_path,
        pfx_path=pfx_path,
        pfx_password=pfx_password,
        signer_name=signer_name,
        signature_name=signature_name
    )
    
    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename=output_name
    )

# =====================================================
# BENGKEL - CUSTOMER LOGIN
# =====================================================
@app.post("/login")
def login_customer(data: LoginReq):
    if data.password != "123456":
        raise HTTPException(status_code=401, detail="Password salah")
    
    query = """
        SELECT DISTINCT cus_name
        FROM wo
        WHERE cus_name = %s
        AND (stat_cancel IS NULL OR stat_cancel = '0')
    """
    df = pd.read_sql(query, engine, params=(data.cus_name,))
    
    if df.empty:
        raise HTTPException(status_code=404, detail="Customer tidak ditemukan")
    
    return {"status": "ok", "cus_name": data.cus_name}

# =====================================================
# WORK ORDER ENDPOINTS
# =====================================================
@app.get("/wo/customer/{cus_name}")
def get_wo_by_customer(cus_name: str):
    query = """
        SELECT
            wo_id,
            mod_id,
            chassis,
            cus_name,
            date_in
        FROM wo
        WHERE cus_name = %s
        ORDER BY date_in DESC
    """
    df = pd.read_sql(query, engine, params=(cus_name,))
    return df.to_dict(orient="records")

@app.get("/wo/customer/{cus_name}/chassis/{chassis}")
def get_wo_by_chassis(cus_name: str, chassis: str):
    query = """
        SELECT
            wo_id,
            mod_id,
            chassis,
            km,
            date_in,
            mechanic
        FROM wo
        WHERE cus_name = %s
        AND chassis = %s
        ORDER BY date_in DESC
    """
    df = pd.read_sql(query, engine, params=(cus_name, chassis))
    return df.to_dict(orient="records")

# =====================================================
# ADMIN ENDPOINTS
# =====================================================
@app.get("/admin/dashboard")
def admin_dashboard():
    query = """
        SELECT
            wo_id,
            no_polisi,
            chassis,
            km,
            next_service_km,
            (next_service_km - km) AS sisa_km
        FROM wo
        WHERE next_service_km IS NOT NULL
        ORDER BY sisa_km ASC
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

@app.get("/admin/forecast")
def admin_forecast():
    query = """
        SELECT
            wo_id,
            chassis,
            mod_id, 
            cus_name,
            km,
            date_in
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        ORDER BY date_in DESC
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        return []
    
    df["km"] = pd.to_numeric(df["km"], errors="coerce")
    df["date_in"] = pd.to_datetime(df["date_in"], errors="coerce")
    df = df.dropna(subset=["km", "date_in"])
    
    today = pd.Timestamp(datetime.today())
    df["days_since_service"] = (today - df["date_in"]).dt.days
    
    DAILY_KM = 40
    SERVICE_INTERVAL = 10000
    
    df["km_sekarang"] = df["km"] + (df["days_since_service"] * DAILY_KM)
    df["km_service_berikutnya"] = (
        ((df["km_sekarang"] // SERVICE_INTERVAL) + 1) * SERVICE_INTERVAL
    )
    df["sisa_km"] = df["km_service_berikutnya"] - df["km_sekarang"]
    df["estimasi_hari"] = (df["sisa_km"] / DAILY_KM).astype(int)
    
    def kategori(hari):
        if hari <= 7:
            return "URGENT"
        elif hari <= 30:
            return "WASPADA"
        return "NORMAL"
    
    df["status"] = df["estimasi_hari"].apply(kategori)
    result = df.sort_values("estimasi_hari").head(17000)
    
    return result[
        [
            "wo_id",
            "chassis",
            "mod_id",
            "cus_name",
            "km",
            "km_sekarang",
            "km_service_berikutnya",
            "estimasi_hari",
            "status",
        ]
    ].to_dict(orient="records")

@app.get("/admin/wo")
def get_admin_wo(
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1),
    search: str | None = None,
    search_by: str = "customer"
):
    offset = (page - 1) * limit
    
    base_query = """
        SELECT
            wo_id,
            chassis,
            mod_id,
            cus_name,
            km,
            date_in
        FROM wo
        WHERE (stat_cancel IS NULL OR stat_cancel = '0')
    """
    
    params = {}
    
    if search and search.strip() != "":
        if search_by == "customer":
            base_query += " AND cus_name ILIKE %(search)s"
        elif search_by == "chassis":
            base_query += " AND chassis ILIKE %(search)s"
        
        params["search"] = f"%{search.strip()}%"
    
    base_query += """
        ORDER BY date_in ASC
        LIMIT %(limit)s OFFSET %(offset)s
    """
    
    params["limit"] = limit
    params["offset"] = offset
    
    df = pd.read_sql(base_query, engine, params=params)
    return df.to_dict(orient="records")

# =====================================================
# INSIGHTS & ANALYTICS
# =====================================================
# @app.get("/admin/insight/top")
# def top_insight(
#     by: str = Query(..., regex="^(customer|chasis)$"),
#     limit: int = Query(10, ge=1, le=1000),
#     offset: int = Query(0, ge=0)
# ):
#     if by == "customer":
#         query = f"""
#             SELECT
#                 cus_name AS label,
#                 COUNT(*) AS total_wo
#             FROM wo
#             WHERE stat_cancel IS NULL OR stat_cancel = '0'
#             GROUP BY cus_name
#             ORDER BY total_wo DESC
#             LIMIT {limit}
#             OFFSET {offset}
#         """
#     else:
#         query = f"""
#             SELECT
#                 chassis AS label,
#                 COUNT(*) AS total_wo
#             FROM wo
#             WHERE
#                 (stat_cancel IS NULL OR stat_cancel = '0')
#                 AND chassis IS NOT NULL
#                 AND chassis <> ''
#             GROUP BY chassis
#             ORDER BY total_wo DESC
#             LIMIT {limit}
#             OFFSET {offset}
#         """
    
#     df = pd.read_sql(query, engine)
#     return df.to_dict(orient="records")

@app.get("/admin/insight/customer-all")
def customer_all():
    query = """
        SELECT
            cus_name,
            COUNT(*) AS total_service
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        GROUP BY cus_name
    """
    df = pd.read_sql(query, engine)
    return df.sort_values("total_service", ascending=False).to_dict(orient="records")

@app.get("/admin/insight/segment-summary")
def segment_summary():
    query = """
        SELECT
            cus_name,
            COUNT(*) AS total_service
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        GROUP BY cus_name
    """
    df = pd.read_sql(query, engine)
    
    def segment(jumlah):
        if jumlah == 1:
            return "One-time"
        elif jumlah <= 5:
            return "Occasional"
        elif jumlah <= 20:
            return "Regular"
        elif jumlah <= 100:
            return "Loyal"
        else:
            return "Fleet"
    
    df["segment"] = df["total_service"].apply(segment)
    
    summary = (
        df.groupby("segment")
        .agg(
            jumlah_customer=("cus_name", "count"),
            total_wo=("total_service", "sum")
        )
        .reset_index()
        .sort_values("total_wo", ascending=False)
    )
    
    return summary.to_dict(orient="records")

# =====================================================
# ASSOCIATION RULES
# =====================================================
# @app.get("/association-rules")
# def get_association_rules(
#     min_support: float = 0.05,
#     min_confidence: float = 0.4
# ):
#     df_oli = pd.read_sql("""
#         SELECT wo_id, sto_name
#         FROM oli
#     """, engine)
    
#     df_part = pd.read_sql("""
#         SELECT wo_id, sto_name
#         FROM part
#     """, engine)
    
#     df_job = pd.read_sql("""
#         SELECT wo_id, lab_name
#         FROM pekerjaan
#     """, engine)
    
#     df_keluhan = pd.read_sql("""
#         SELECT wo_id, remark
#         FROM keluhan
#     """, engine)
    
#     df_oli["item"] = "OLI_" + df_oli["sto_name"]
#     df_part["item"] = "PART_" + df_part["sto_name"]
#     df_job["item"] = "JOB_" + df_job["lab_name"]
#     df_keluhan["item"] = "KELUHAN_" + df_keluhan["remark"]
    
#     df_tx = pd.concat([
#         df_oli[["wo_id", "item"]],
#         df_part[["wo_id", "item"]],
#         df_job[["wo_id", "item"]],
#         df_keluhan[["wo_id", "item"]],
#     ])
    
#     basket = (
#         df_tx
#         .groupby(["wo_id", "item"])["item"]
#         .count()
#         .unstack()
#         .fillna(0)
#     )
#     basket = basket > 0
    
#     frequent_itemsets = apriori(
#         basket,
#         min_support=min_support,
#         use_colnames=True
#     )
    
#     rules = association_rules(
#         frequent_itemsets,
#         metric="confidence",
#         min_threshold=min_confidence
#     )
    
#     rules = rules.sort_values("lift", ascending=False)
    
#     return rules.head(50).to_dict(orient="records")

# # =====================================================
# # STOK & FORECAST
# # =====================================================
# @app.get("/stok/top")
# def top_stok(
#     filter: str = Query(
#         "7d",
#         enum=["yesterday", "7d", "1m", "3m", "1y", "all"]
#     )
# ):
#     interval_map = {
#         "yesterday": "1 day",
#         "7d": "7 days",
#         "1m": "1 month",
#         "3m": "3 months",
#         "1y": "1 year"
#     }
    
#     if filter == "all":
#         df_oli = pd.read_sql("""
#             SELECT
#                 sto_name AS nama,
#                 COUNT(*) AS total
#             FROM oli
#             GROUP BY sto_name
#             ORDER BY total DESC
#             LIMIT 100
#         """, engine)
#     else:
#         interval = interval_map[filter]
#         df_oli = pd.read_sql(f"""
#             WITH last_date AS (
#                 SELECT MAX(trx_date) AS max_date FROM oli
#             )
#             SELECT
#                 o.sto_name AS nama,
#                 COUNT(*) AS total
#             FROM oli o, last_date
#             WHERE o.trx_date >= last_date.max_date - INTERVAL '{interval}'
#             GROUP BY o.sto_name
#             ORDER BY total DESC
#             LIMIT 100
#         """, engine)
    
#     if filter == "all":
#         df_part = pd.read_sql("""
#             SELECT
#                 sto_name AS nama,
#                 COUNT(*) AS total
#             FROM part
#             GROUP BY sto_name
#             ORDER BY total DESC
#             LIMIT 100
#         """, engine)
#     else:
#         interval = interval_map[filter]
#         df_part = pd.read_sql(f"""
#             WITH last_date AS (
#                 SELECT MAX(trx_date) AS max_date FROM part
#             )
#             SELECT
#                 p.sto_name AS nama,
#                 COUNT(*) AS total
#             FROM part p, last_date
#             WHERE p.trx_date >= last_date.max_date - INTERVAL '{interval}'
#             GROUP BY p.sto_name
#             ORDER BY total DESC
#             LIMIT 100
#         """, engine)
    
#     return {
#         "filter": filter,
#         "oli": df_oli.to_dict(orient="records"),
#         "part": df_part.to_dict(orient="records")
#     }

# @app.get("/forecast/oli")
# def forecast_oli(
#     window: str = Query("7d", enum=["7d", "1m", "3m", "1y", "all"])
# ):
#     interval_map = {
#         "7d": "7 days",
#         "1m": "1 month",
#         "3m": "3 months",
#         "1y": "1 year"
#     }
    
#     if window == "all":
#         df = pd.read_sql("""
#             SELECT
#                 trx_date::date AS date,
#                 sto_name AS oli,
#                 COUNT(*) AS qty
#             FROM oli
#             GROUP BY trx_date::date, sto_name
#             ORDER BY date ASC
#         """, engine)
#     else:
#         interval = interval_map[window]
#         df = pd.read_sql(f"""
#             WITH last_date AS (
#                 SELECT MAX(trx_date) AS max_date FROM oli
#             )
#             SELECT
#                 o.trx_date::date AS date,
#                 o.sto_name AS oli,
#                 COUNT(*) AS qty
#             FROM oli o, last_date
#             WHERE o.trx_date >= last_date.max_date - INTERVAL '{interval}'
#             GROUP BY o.trx_date::date, o.sto_name
#             ORDER BY date ASC
#         """, engine)
    
#     if df.empty:
#         return {"data": []}
    
#     results = []
    
#     for oli_name, g in df.groupby("oli"):
#         g = g.sort_values("date")
#         g["t"] = np.arange(len(g))
        
#         X = g[["t"]]
#         y = g["qty"]
        
#         model = XGBRegressor(
#             n_estimators=50,
#             max_depth=3,
#             learning_rate=0.1,
#             objective="reg:squarederror"
#         )
#         model.fit(X, y)
        
#         future_t = np.array([[len(g) + i] for i in range(1, 8)])
#         forecast = model.predict(future_t)
        
#         results.append({
#             "oli": oli_name,
#             "prediksi_qty": float(np.sum(forecast))
#         })
    
#     top5 = sorted(
#         results,
#         key=lambda x: x["prediksi_qty"],
#         reverse=True
#     )[:5]
    
#     return {
#         "window": window,
#         "model": "XGBoost Regressor",
#         "insight": "Top 5 oli paling berpotensi digunakan",
#         "data": top5
#     }

# @app.get("/forecast/part")
# def forecast_part(
#     window: str = Query("7d", enum=["7d", "1m", "3m", "1y", "all"])
# ):
#     interval_map = {
#         "7d": "7 days",
#         "1m": "1 month",
#         "3m": "3 months",
#         "1y": "1 year"
#     }
    
#     if window == "all":
#         df = pd.read_sql("""
#             SELECT
#                 trx_date::date AS date,
#                 sto_name AS part,
#                 COUNT(*) AS qty
#             FROM part
#             GROUP BY trx_date::date, sto_name
#             ORDER BY date ASC
#         """, engine)
#     else:
#         interval = interval_map[window]
#         df = pd.read_sql(f"""
#             WITH last_date AS (
#                 SELECT MAX(trx_date) AS max_date FROM part
#             )
#             SELECT
#                 p.trx_date::date AS date,
#                 p.sto_name AS part,
#                 COUNT(*) AS qty
#             FROM part p, last_date
#             WHERE p.trx_date >= last_date.max_date - INTERVAL '{interval}'
#             GROUP BY p.trx_date::date, p.sto_name
#             ORDER BY date ASC
#         """, engine)
    
#     if df.empty:
#         return {"data": []}
    
#     results = []
    
#     for part_name, g in df.groupby("part"):
#         g = g.sort_values("date")
#         g["t"] = np.arange(len(g))
        
#         X = g[["t"]]
#         y = g["qty"]
        
#         model = XGBRegressor(
#             n_estimators=50,
#             max_depth=3,
#             learning_rate=0.1,
#             objective="reg:squarederror"
#         )
#         model.fit(X, y)
        
#         future_t = np.array([[len(g) + i] for i in range(1, 8)])
#         forecast = model.predict(future_t)
        
#         results.append({
#             "part": part_name,
#             "prediksi_qty": float(np.sum(forecast))
#         })
    
#     top5 = sorted(
#         results,
#         key=lambda x: x["prediksi_qty"],
#         reverse=True
#     )[:5]
    
#     return {
#         "window": window,
#         "model": "XGBoost Regressor",
#         "insight": "Top 5 part paling berpotensi digunakan",
#         "data": top5
#     }

# =====================================================
# CHASSIS INSIGHTS
# =====================================================
# =====================================================
# CHASSIS INSIGHTS - BAGIAN YANG DIPERBAIKI
# =====================================================
# Ganti endpoint /chassis/{chassis}/insight dengan kode di bawah ini

@app.get("/chassis/{chassis}/insight")
def chassis_full_insight(chassis: str):
    df_wo = pd.read_sql("""
    SELECT
        wo_id,
        mod_id,
        typ_id,
        engine,
        mgt_id,
        km,
        date_in
    FROM wo
    WHERE chassis = %(chassis)s
      AND (stat_cancel IS NULL OR stat_cancel = '0')
      AND km IS NOT NULL
      AND km::text ~ '^[0-9]+$'
    ORDER BY date_in ASC
    """, con=engine, params={'chassis': chassis})
    
    if df_wo.empty:
        raise HTTPException(status_code=404, detail="Chassis tidak ditemukan")
    
    df_wo["km"] = df_wo["km"].astype(int)
    df_wo["date_in"] = pd.to_datetime(df_wo["date_in"], errors="coerce")
    df_wo = df_wo.dropna(subset=["date_in"])
    
    wo_ids = df_wo["wo_id"].tolist()
    last = df_wo.iloc[-1]
    
    service_km = df_wo["km"].tolist()
    
    if len(service_km) >= 2:
        avg_interval = int(df_wo["km"].diff().dropna().mean())
    else:
        avg_interval = 10000
    
    km_terakhir = int(last["km"])
    prediksi_service_km = km_terakhir + avg_interval
    
    # ✅ PERBAIKAN: Ambil data dengan JOIN ke tabel wo menggunakan chassis
    # Bukan pakai wo_ids lagi, tapi langsung JOIN dengan chassis
    
    # KELUHAN - JOIN dengan wo
    keluhan_hist = pd.read_sql("""
        SELECT DISTINCT k.remark
        FROM keluhan k
        INNER JOIN wo w ON k.wo_id = w.wo_id
        WHERE w.chassis = %(chassis)s
        AND k.remark IS NOT NULL
        AND (w.stat_cancel IS NULL OR w.stat_cancel = '0')
    """, engine, params={'chassis': chassis})['remark'].tolist()
    
    # PEKERJAAN - JOIN dengan wo
    pekerjaan_hist = pd.read_sql("""
        SELECT DISTINCT p.lab_name
        FROM pekerjaan p
        INNER JOIN wo w ON p.wo_id = w.wo_id
        WHERE w.chassis = %(chassis)s
        AND (w.stat_cancel IS NULL OR w.stat_cancel = '0')
    """, engine, params={'chassis': chassis})['lab_name'].tolist()
    
    # PART - JOIN dengan wo
    part_hist = pd.read_sql("""
        SELECT DISTINCT p.sto_name
        FROM part p
        INNER JOIN wo w ON p.wo_id = w.wo_id
        WHERE w.chassis = %(chassis)s
        AND (w.stat_cancel IS NULL OR w.stat_cancel = '0')
    """, engine, params={'chassis': chassis})['sto_name'].tolist()
    
    # OLI - JOIN dengan wo
    oli_hist = pd.read_sql("""
        SELECT DISTINCT o.sto_name
        FROM oli o
        INNER JOIN wo w ON o.wo_id = w.wo_id
        WHERE w.chassis = %(chassis)s
        AND (w.stat_cancel IS NULL OR w.stat_cancel = '0')
    """, engine, params={'chassis': chassis})['sto_name'].tolist()
    
    # Insight mobil sejenis
    km_min = max(km_terakhir - 5000, 0)
    km_max = km_terakhir + 5000
    
    df_similar = pd.read_sql(
        text("""
            SELECT wo_id
            FROM wo
            WHERE mod_id = :mod_id
            AND engine = :engine
            AND mgt_id = :mgt_id
            AND km::INTEGER BETWEEN :km_min AND :km_max
            AND (stat_cancel IS NULL OR stat_cancel = '0')
        """),
        engine,
        params={
            "mod_id": last["mod_id"],
            "engine": last["engine"],
            "mgt_id": last["mgt_id"],
            "km_min": km_min,
            "km_max": km_max
        }
    )
    
    similar_ids = df_similar["wo_id"].tolist()
    
    def top_similar(query, limit):
        if not similar_ids:
            return []
        df = pd.read_sql(text(query), engine, params={"wo_ids": similar_ids})
        return df.iloc[:, 0].tolist()
    
    keluhan_similar = top_similar("""
        SELECT remark, COUNT(*) total
        FROM keluhan
        WHERE wo_id = ANY(:wo_ids)
        AND remark IS NOT NULL
        GROUP BY remark
        ORDER BY total DESC
        LIMIT 5
    """, 5)
    
    part_similar = top_similar("""
        SELECT sto_name, COUNT(*) total
        FROM part
        WHERE wo_id = ANY(:wo_ids)
        GROUP BY sto_name
        ORDER BY total DESC
        LIMIT 5
    """, 5)
    
    oli_similar = top_similar("""
        SELECT sto_name, COUNT(*) total
        FROM oli
        WHERE wo_id = ANY(:wo_ids)
        GROUP BY sto_name
        ORDER BY total DESC
        LIMIT 3
    """, 3)
    
    return {
        "chassis": chassis,
        "model": last["mod_id"],
        "tipe": last["typ_id"],
        "engine": last["engine"],
        "transmisi": last["mgt_id"],
        
        "km_terakhir": km_terakhir,
        "total_service": len(wo_ids),
        "service_km": service_km,
        
        "interval_service_rata2_km": avg_interval,
        "prediksi_service_km": prediksi_service_km,
        
        "history": {
            "keluhan": keluhan_hist,
            "pekerjaan": pekerjaan_hist,
            "part": part_hist,
            "oli": oli_hist
        },
        
        "insight_mobil_sejenis": {
            "total_wo": len(similar_ids),
            "km_range": f"{km_min} - {km_max}",
            "keluhan_potensial": keluhan_similar,
            "part_potensial": part_similar,
            "oli_potensial": oli_similar
        }
    }
@app.get("/chassis/{chassis}/history-by-date")
def chassis_history_by_date(chassis: str):
    df_wo = pd.read_sql("""
        SELECT
            wo_id,
            date_in,
            km
        FROM wo
        WHERE chassis = %(chassis)s
          AND (stat_cancel IS NULL OR stat_cancel = '0')
          AND date_in IS NOT NULL
        ORDER BY date_in ASC
    """, engine, params={"chassis": chassis})
    
    if df_wo.empty:
        raise HTTPException(status_code=404, detail="Chassis not found")
    
    df_wo["date_in"] = pd.to_datetime(df_wo["date_in"], errors="coerce")
    
    result = []
    
    for _, row in df_wo.iterrows():
        wo_id = row["wo_id"]
        
        pekerjaan = pd.read_sql("""
            SELECT lab_name
            FROM pekerjaan
            WHERE wo_id = %(wo_id)s
        """, engine, params={"wo_id": wo_id})["lab_name"].dropna().tolist()
        
        part = pd.read_sql("""
            SELECT sto_name
            FROM part
            WHERE wo_id = %(wo_id)s
        """, engine, params={"wo_id": wo_id})["sto_name"].dropna().tolist()
        
        oli = pd.read_sql("""
            SELECT sto_name
            FROM oli
            WHERE wo_id = %(wo_id)s
        """, engine, params={"wo_id": wo_id})["sto_name"].dropna().tolist()
        
        result.append({
            "date": row["date_in"].strftime("%d-%m-%Y"),
            "wo_id": wo_id,
            "km": int(row["km"]) if row["km"] else None,
            "service": pekerjaan,
            "part": part,
            "oli": oli
        })
    
    return {
        "chassis": chassis,
        "history": result
    }

# =====================================================
# EXCEL IMPORT
# =====================================================
REQUIRED_COLUMNS = {
    "wo_id", "chassis", "gro_id", "mod_id", "mgt_id", "typ_id",
    "cha_remark", "engine", "car_id", "ref_id", "inv_id",
    "date_in", "date_end", "date_out", "date_inv",
    "cus_id", "km", "cus_name",
    "frontman", "mechanic", "teamleader", "finalchecker",
    "remark", "stat_cancel"
}

@app.post("/api/import-excel")
async def import_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="File harus .xlsx")
    
    df = pd.read_excel(file.file)
    
    if not REQUIRED_COLUMNS.issubset(df.columns):
        missing = REQUIRED_COLUMNS - set(df.columns)
        raise HTTPException(
            status_code=400,
            detail=f"Kolom kurang: {', '.join(missing)}"
        )
    
    for _, row in df.iterrows():
        data = WorkOrder(
            wo_id=row["wo_id"],
            chassis=row["chassis"],
            gro_id=row["gro_id"],
            mod_id=row["mod_id"],
            mgt_id=row["mgt_id"],
            typ_id=row["typ_id"],
            cha_remark=row["cha_remark"],
            engine=row["engine"],
            car_id=row["car_id"],
            ref_id=row["ref_id"],
            inv_id=row["inv_id"],
            
            date_in=pd.to_datetime(row["date_in"], errors="coerce"),
            date_end=pd.to_datetime(row["date_end"], errors="coerce"),
            date_out=pd.to_datetime(row["date_out"], errors="coerce"),
            date_inv=pd.to_datetime(row["date_inv"], errors="coerce"),
            
            cus_id=row["cus_id"],
            km=row["km"],
            cus_name=row["cus_name"],
            
            frontman=row["frontman"],
            mechanic=row["mechanic"],
            teamleader=row["teamleader"],
            finalchecker=row["finalchecker"],
            
            remark=row["remark"],
            stat_cancel=bool(row["stat_cancel"])
        )
        db.add(data)
    
    db.commit()
    
    return {
        "success": True,
        "total_rows": len(df)
    }

@app.post("/create-transaction")
async def create_transaction(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        if not file.filename.endswith((".xlsx", ".xls")):
            raise HTTPException(status_code=400, detail="File harus Excel")
        
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        df = df.where(pd.notnull(df), None)
        
        inserted = 0
        skipped = 0
        
        for _, row in df.iterrows():
            # CEGAH DUPLIKAT
            if db.get(WorkOrder, row["wo_id"]):
                skipped += 1
                continue
            
            wo = WorkOrder(
                wo_id=row["wo_id"],
                chassis=row["chassis"],
                gro_id=row["gro_id"],
                mod_id=row["mod_id"],
                mgt_id=row["mgt_id"],
                typ_id=row["typ_id"],
                cha_remark=row["cha_remark"],
                engine=row["engine"],
                car_id=row["car_id"],
                ref_id=row["ref_id"],
                inv_id=row["inv_id"],
                date_in=row["date_in"].date() if row["date_in"] else None,
                date_end=row["date_end"].date() if row["date_end"] else None,
                date_out=row["date_out"].date() if row["date_out"] else None,
                date_inv=row["date_inv"].date() if row["date_inv"] else None,
                cus_id=int(row["cus_id"]),
                km=int(row["km"]),
                cus_name=row["cus_name"],
                frontman=row["frontman"],
                mechanic=row["mechanic"],
                teamleader=row["teamleader"],
                finalchecker=row["finalchecker"],
                remark=row["remark"],
                stat_cancel=bool(row["stat_cancel"]),
            )
            db.add(wo)
            inserted += 1
        
        db.commit()
        
        return {
            "status": "success",
            "inserted": inserted,
            "skipped_duplicate": skipped
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# =====================================================
# API LOGGING MIDDLEWARE
# =====================================================
@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    
    if request.method == "GET":
        query = text("""
            INSERT INTO api_log (method, path, ip_address, status_code)
            VALUES (:method, :path, :ip, :status)
        """)
        
        with engine.begin() as conn:
            conn.execute(query, {
                "method": request.method,
                "path": request.url.path,
                "ip": request.client.host,
                "status": response.status_code
            })
    
    return response
    ###################33
    # =====================================================
# DEBUG ENDPOINTS - Tambahkan di backend FastAPI
# =====================================================

@app.get("/debug/part/{chassis}")
def debug_part_data(chassis: str):
    """
    Endpoint debug untuk cek kenapa data part tidak muncul
    """
    result = {
        "chassis": chassis,
        "checks": {}
    }
    
    # 1. Cek WO_ID untuk chassis ini
    df_wo = pd.read_sql("""
        SELECT wo_id, chassis, km, date_in
        FROM wo
        WHERE chassis = %(chassis)s
        AND (stat_cancel IS NULL OR stat_cancel = '0')
        ORDER BY date_in DESC
    """, engine, params={'chassis': chassis})
    
    if df_wo.empty:
        result["checks"]["wo_found"] = False
        result["error"] = "Tidak ada WO untuk chassis ini"
        return result
    
    result["checks"]["wo_found"] = True
    result["wo_count"] = len(df_wo)
    result["wo_ids"] = df_wo['wo_id'].tolist()
    
    # 2. Cek total data part di database
    df_total_part = pd.read_sql("SELECT COUNT(*) as total FROM part", engine)
    result["checks"]["total_part_in_db"] = int(df_total_part['total'][0])
    
    # 3. Cek part dengan wo_id dari chassis ini (tanpa JOIN)
    wo_ids = df_wo['wo_id'].tolist()
    placeholders = ','.join(['%s'] * len(wo_ids))
    query_part_direct = f"""
        SELECT wo_id, sto_name, qty
        FROM part
        WHERE wo_id IN ({placeholders})
    """
    df_part_direct = pd.read_sql(query_part_direct, engine, params=wo_ids)
    
    result["checks"]["part_found_direct"] = len(df_part_direct) > 0
    result["part_count_direct"] = len(df_part_direct)
    if not df_part_direct.empty:
        result["part_data_direct"] = df_part_direct.to_dict(orient="records")
    
    # 4. Cek part dengan JOIN (query yang dipakai di endpoint)
    df_part_join = pd.read_sql("""
        SELECT DISTINCT p.sto_name, p.wo_id
        FROM part p
        INNER JOIN wo w ON p.wo_id = w.wo_id
        WHERE w.chassis = %(chassis)s
        AND (w.stat_cancel IS NULL OR w.stat_cancel = '0')
    """, engine, params={'chassis': chassis})
    
    result["checks"]["part_found_join"] = len(df_part_join) > 0
    result["part_count_join"] = len(df_part_join)
    if not df_part_join.empty:
        result["part_data_join"] = df_part_join.to_dict(orient="records")
        result["part_names"] = df_part_join['sto_name'].tolist()
    
    # 5. Cek sample wo_id yang ada di tabel part
    df_sample_part_wo = pd.read_sql("""
        SELECT DISTINCT wo_id 
        FROM part 
        LIMIT 10
    """, engine)
    result["sample_wo_ids_in_part_table"] = df_sample_part_wo['wo_id'].tolist()
    
    # 6. Cek apakah ada match antara wo_id
    if not df_sample_part_wo.empty:
        common_wo_ids = set(wo_ids) & set(df_sample_part_wo['wo_id'].tolist())
        result["checks"]["wo_id_match"] = len(common_wo_ids) > 0
        result["matching_wo_ids"] = list(common_wo_ids)
    
    # 7. Cek tipe data kolom wo_id
    df_col_type = pd.read_sql("""
        SELECT 
            table_name,
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_name IN ('wo', 'part')
        AND column_name = 'wo_id'
    """, engine)
    result["column_types"] = df_col_type.to_dict(orient="records")
    
    return result


@app.get("/debug/part/all")
def debug_all_part():
    """
    Tampilkan semua data part (limit 20)
    """
    df = pd.read_sql("""
        SELECT * FROM part LIMIT 20
    """, engine)
    
    return {
        "total_shown": len(df),
        "data": df.to_dict(orient="records")
    }


@app.get("/debug/test-join/{chassis}")
def test_join_queries(chassis: str):
    """
    Test berbagai variasi query JOIN
    """
    results = {}
    
    # Test 1: JOIN dengan INNER
    try:
        df1 = pd.read_sql("""
            SELECT p.sto_name, p.wo_id
            FROM part p
            INNER JOIN wo w ON p.wo_id = w.wo_id
            WHERE w.chassis = %(chassis)s
        """, engine, params={'chassis': chassis})
        results["inner_join"] = {
            "success": True,
            "count": len(df1),
            "data": df1.to_dict(orient="records") if not df1.empty else []
        }
    except Exception as e:
        results["inner_join"] = {"success": False, "error": str(e)}
    
    # Test 2: JOIN dengan LEFT (ambil semua wo meski part kosong)
    try:
        df2 = pd.read_sql("""
            SELECT w.wo_id, p.sto_name
            FROM wo w
            LEFT JOIN part p ON w.wo_id = p.wo_id
            WHERE w.chassis = %(chassis)s
        """, engine, params={'chassis': chassis})
        results["left_join"] = {
            "success": True,
            "count": len(df2),
            "data": df2.to_dict(orient="records") if not df2.empty else []
        }
    except Exception as e:
        results["left_join"] = {"success": False, "error": str(e)}
    
    # Test 3: Cek wo_id dengan TRIM (hilangkan spasi)
    try:
        df3 = pd.read_sql("""
            SELECT p.sto_name
            FROM part p
            INNER JOIN wo w ON TRIM(p.wo_id) = TRIM(w.wo_id)
            WHERE w.chassis = %(chassis)s
        """, engine, params={'chassis': chassis})
        results["trim_join"] = {
            "success": True,
            "count": len(df3),
            "data": df3.to_dict(orient="records") if not df3.empty else []
        }
    except Exception as e:
        results["trim_join"] = {"success": False, "error": str(e)}
    
    # Test 4: Case insensitive
    try:
        df4 = pd.read_sql("""
            SELECT p.sto_name
            FROM part p
            INNER JOIN wo w ON UPPER(p.wo_id) = UPPER(w.wo_id)
            WHERE w.chassis = %(chassis)s
        """, engine, params={'chassis': chassis})
        results["case_insensitive_join"] = {
            "success": True,
            "count": len(df4),
            "data": df4.to_dict(orient="records") if not df4.empty else []
        }
    except Exception as e:
        results["case_insensitive_join"] = {"success": False, "error": str(e)}
    