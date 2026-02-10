# Tambahkan endpoint ini ke file app.py Anda (sudah ada di dokumen 3)
# Ini adalah kode lengkap untuk endpoint analytics yang diperlukan

# Pastikan endpoint-endpoint ini ada di app.py:

# 1. /admin/insight/customer-all - SUDAH ADA ✓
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


# 2. /admin/insight/segment-summary - SUDAH ADA ✓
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


# 3. /admin/forecast - SUDAH ADA ✓
# Endpoint ini sudah ada di app.py


# =====================================================
# ENDPOINT TAMBAHAN UNTUK ANALYTICS (OPSIONAL)
# =====================================================

# Top Chassis
@app.get("/admin/insight/top-chassis")
def top_chassis(limit: int = Query(10, ge=1, le=100)):
    query = """
        SELECT
            chassis,
            COUNT(*) AS total_service,
            MAX(date_in) AS last_service
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        AND chassis IS NOT NULL
        AND chassis != ''
        GROUP BY chassis
        ORDER BY total_service DESC
        LIMIT %(limit)s
    """
    df = pd.read_sql(query, engine, params={"limit": limit})
    return df.to_dict(orient="records")


# Monthly Trend
@app.get("/admin/insight/monthly-trend")
def monthly_trend(months: int = Query(12, ge=1, le=24)):
    query = """
        SELECT
            DATE_TRUNC('month', date_in) AS month,
            COUNT(*) AS total_wo
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        AND date_in >= CURRENT_DATE - INTERVAL '%(months)s months'
        GROUP BY DATE_TRUNC('month', date_in)
        ORDER BY month DESC
    """
    df = pd.read_sql(query, engine, params={"months": months})
    df["month"] = df["month"].dt.strftime("%Y-%m")
    return df.to_dict(orient="records")


# Service by Model
@app.get("/admin/insight/by-model")
def service_by_model():
    query = """
        SELECT
            mod_id,
            COUNT(*) AS total_service
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        AND mod_id IS NOT NULL
        GROUP BY mod_id
        ORDER BY total_service DESC
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")


# Average KM by Customer
@app.get("/admin/insight/avg-km-by-customer")
def avg_km_by_customer(limit: int = Query(10, ge=1, le=100)):
    query = """
        SELECT
            cus_name,
            AVG(km::INTEGER) AS avg_km,
            COUNT(*) AS total_service
        FROM wo
        WHERE stat_cancel IS NULL OR stat_cancel = '0'
        AND km IS NOT NULL
        AND km::text ~ '^[0-9]+$'
        GROUP BY cus_name
        HAVING COUNT(*) >= 3
        ORDER BY avg_km DESC
        LIMIT %(limit)s
    """
    df = pd.read_sql(query, engine, params={"limit": limit})
    return df.to_dict(orient="records")