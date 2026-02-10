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
    