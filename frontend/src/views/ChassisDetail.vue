<template>
  <div class="chassis-detail-page">
    <button @click="goBack" class="btn-back">← Kembali</button>
    
    <!-- Debug Info -->
    <div class="debug-info" v-if="showDebug">
      <p><strong>Chassis from route:</strong> {{ chassisParam }}</p>
      <p><strong>Loading:</strong> {{ loading }}</p>
      <p><strong>Loading History:</strong> {{ loadingHistory }}</p>
      <p><strong>Has Insight:</strong> {{ !!insight }}</p>
      <p><strong>Has History:</strong> {{ history.length }}</p>
      <p><strong>Error:</strong> {{ errorMessage }}</p>
    </div>
    
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>Memuat data chassis...</p>
    </div>
    
    <div v-else-if="errorMessage" class="error-box">
      <h3>❌ Error</h3>
      <p>{{ errorMessage }}</p>
      <button @click="retryFetch" class="btn-retry">Coba Lagi</button>
    </div>
    
    <div v-else-if="insight">
      <!-- Header Section -->
      <div class="header-section">
        <h1>🚗 Detail Chassis: {{ insight.chassis }}</h1>
        <div class="car-info">
          <span><strong>Model:</strong> {{ insight.model || '-' }}</span>
          <span><strong>Tipe:</strong> {{ insight.tipe || '-' }}</span>
          <span><strong>Engine:</strong> {{ insight.engine || '-' }}</span>
          <span><strong>Transmisi:</strong> {{ insight.transmisi || '-' }}</span>
        </div>
      </div>
      
      <!-- Stats Grid -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon">📊</div>
          <div class="stat-content">
            <h3>KM Terakhir</h3>
            <p class="stat-value">{{ formatNumber(insight.km_terakhir) }}</p>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon">🔧</div>
          <div class="stat-content">
            <h3>Total Service</h3>
            <p class="stat-value">{{ insight.total_service }}</p>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon">📏</div>
          <div class="stat-content">
            <h3>Interval Rata-rata</h3>
            <p class="stat-value">{{ formatNumber(insight.interval_service_rata2_km) }} km</p>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon">🎯</div>
          <div class="stat-content">
            <h3>Prediksi Service</h3>
            <p class="stat-value">{{ formatNumber(insight.prediksi_service_km) }} km</p>
          </div>
        </div>
      </div>
      
      <!-- Riwayat KM Service -->
      <div class="section">
        <h2>📈 Riwayat KM Service</h2>
        <div class="km-list" v-if="insight.service_km && insight.service_km.length">
          <span v-for="(km, idx) in insight.service_km" :key="idx" class="km-badge">
            {{ formatNumber(km) }} km
          </span>
        </div>
        <p v-else class="empty-text">Tidak ada data</p>
      </div>
      
      <!-- History Service -->
      <div class="section">
        <h2>🔍 History Service</h2>
        <div class="history-grid">
          <div class="history-box">
            <h3>😟 Keluhan</h3>
            <ul v-if="insight.history.keluhan && insight.history.keluhan.length">
              <li v-for="(item, idx) in insight.history.keluhan" :key="idx">{{ item }}</li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
          
          <div class="history-box">
            <h3>🔨 Pekerjaan</h3>
            <ul v-if="insight.history.pekerjaan && insight.history.pekerjaan.length">
              <li v-for="(item, idx) in insight.history.pekerjaan" :key="idx">{{ item }}</li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
          
          <div class="history-box">
            <h3>⚙️ Part</h3>
            <ul v-if="insight.history.part && insight.history.part.length">
              <li v-for="(item, idx) in insight.history.part" :key="idx">{{ item }}</li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
          
          <div class="history-box">
            <h3>🛢️ Oli</h3>
            <ul v-if="insight.history.oli && insight.history.oli.length">
              <li v-for="(item, idx) in insight.history.oli" :key="idx">{{ item }}</li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
        </div>
      </div>
      
      <!-- Insight Mobil Sejenis -->
      <div class="section">
        <h2>💡 Insight Mobil Sejenis</h2>
        <p class="insight-info">
          Berdasarkan <strong>{{ insight.insight_mobil_sejenis.total_wo }}</strong> mobil sejenis 
          dengan range KM <strong>{{ insight.insight_mobil_sejenis.km_range }}</strong>
        </p>
        
        <div class="insight-grid">
          <div class="insight-box">
            <h3>⚠️ Keluhan Potensial</h3>
            <ul v-if="insight.insight_mobil_sejenis.keluhan_potensial && insight.insight_mobil_sejenis.keluhan_potensial.length">
              <li v-for="(item, idx) in insight.insight_mobil_sejenis.keluhan_potensial" :key="idx">
                {{ item }}
              </li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
          
          <div class="insight-box">
            <h3>🔩 Part Potensial</h3>
            <ul v-if="insight.insight_mobil_sejenis.part_potensial && insight.insight_mobil_sejenis.part_potensial.length">
              <li v-for="(item, idx) in insight.insight_mobil_sejenis.part_potensial" :key="idx">
                {{ item }}
              </li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
          
          <div class="insight-box">
            <h3>🛢️ Oli Potensial</h3>
            <ul v-if="insight.insight_mobil_sejenis.oli_potensial && insight.insight_mobil_sejenis.oli_potensial.length">
              <li v-for="(item, idx) in insight.insight_mobil_sejenis.oli_potensial" :key="idx">
                {{ item }}
              </li>
            </ul>
            <p v-else class="empty-text">Tidak ada data</p>
          </div>
        </div>
      </div>
      
      <!-- Timeline Service -->
      <div class="section">
        <h2>📅 Timeline Service</h2>
        <div v-if="loadingHistory" class="loading">
          <div class="spinner"></div>
          <p>Memuat timeline...</p>
        </div>
        <div v-else-if="history && history.length" class="timeline">
          <div v-for="(item, idx) in history" :key="idx" class="timeline-item">
            <div class="timeline-date">📆 {{ item.date }}</div>
            <div class="timeline-content">
              <h4>WO: {{ item.wo_id }} - KM: {{ formatNumber(item.km) }}</h4>
              <div class="timeline-details">
                <div v-if="item.service && item.service.length">
                  <strong>Pekerjaan:</strong> {{ item.service.join(', ') }}
                </div>
                <div v-if="item.part && item.part.length">
                  <strong>Part:</strong> {{ item.part.join(', ') }}
                </div>
                <div v-if="item.oli && item.oli.length">
                  <strong>Oli:</strong> {{ item.oli.join(', ') }}
                </div>
              </div>
            </div>
          </div>
        </div>
        <p v-else class="empty-text">Tidak ada data timeline</p>
      </div>
    </div>
    
    <div v-else class="empty-state">
      <h2>🔍 Data Tidak Ditemukan</h2>
      <p>Chassis tidak ditemukan atau belum ada data</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChassisDetail',
  data() {
    return {
      insight: null,
      history: [],
      loading: true,
      loadingHistory: true,
      errorMessage: null,
      chassisParam: '',
      apiUrl: 'http://localhost:8000',
      showDebug: false // Set true untuk debugging
    }
  },
  methods: {
    goBack() {
      this.$router.back()
    },
    
    async fetchInsight() {
      this.loading = true
      this.errorMessage = null
      this.chassisParam = this.$route.params.chassis
      
      console.log('Fetching insight for chassis:', this.chassisParam)
      
      try {
        const url = `${this.apiUrl}/chassis/${this.chassisParam}/insight`
        console.log('Fetching from:', url)
        
        const response = await fetch(url)
        
        console.log('Response status:', response.status)
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        const data = await response.json()
        console.log('Insight data received:', data)
        
        this.insight = data
      } catch (error) {
        console.error('Error fetching insight:', error)
        this.errorMessage = `Gagal memuat data: ${error.message}`
      } finally {
        this.loading = false
      }
    },
    
    async fetchHistory() {
      this.loadingHistory = true
      const chassis = this.$route.params.chassis
      
      console.log('Fetching history for chassis:', chassis)
      
      try {
        const url = `${this.apiUrl}/chassis/${chassis}/history-by-date`
        console.log('Fetching from:', url)
        
        const response = await fetch(url)
        
        console.log('History response status:', response.status)
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        const data = await response.json()
        console.log('History data received:', data)
        
        this.history = data.history || []
      } catch (error) {
        console.error('Error fetching history:', error)
        // Don't show error for history, just log it
      } finally {
        this.loadingHistory = false
      }
    },
    
    retryFetch() {
      this.fetchInsight()
      this.fetchHistory()
    },
    
    formatNumber(num) {
      if (!num && num !== 0) return '-'
      return num.toLocaleString('id-ID')
    }
  },
  
  mounted() {
    console.log('ChassisDetail mounted')
    console.log('Route params:', this.$route.params)
    
    if (!this.$route.params.chassis) {
      this.errorMessage = 'Chassis parameter tidak ditemukan'
      this.loading = false
      return
    }
    
    this.fetchInsight()
    this.fetchHistory()
  }
}
</script>

<style scoped>
.chassis-detail-page {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.btn-back {
  margin-bottom: 1.5rem;
  padding: 0.75rem 1.5rem;
  background-color: #95a5a6;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: background-color 0.2s;
}

.btn-back:hover {
  background-color: #7f8c8d;
}

/* Debug Info */
.debug-info {
  background: #fff3cd;
  border: 1px solid #ffc107;
  padding: 1rem;
  border-radius: 6px;
  margin-bottom: 1rem;
  font-size: 0.9rem;
}

.debug-info p {
  margin: 0.25rem 0;
}

/* Loading */
.loading {
  text-align: center;
  padding: 3rem;
  color: #7f8c8d;
}

.spinner {
  border: 4px solid #f3f3f3;
  border-top: 4px solid #3498db;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Error Box */
.error-box {
  background: #fee;
  border: 2px solid #e74c3c;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
}

.error-box h3 {
  color: #e74c3c;
  margin-bottom: 1rem;
}

.btn-retry {
  margin-top: 1rem;
  padding: 0.75rem 1.5rem;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
}

.btn-retry:hover {
  background-color: #2980b9;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 8px;
}

.empty-state h2 {
  color: #7f8c8d;
  margin-bottom: 1rem;
}

.empty-text {
  color: #95a5a6;
  font-style: italic;
  margin: 1rem 0;
}

/* Header */
.header-section {
  margin-bottom: 2rem;
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.header-section h1 {
  margin-bottom: 1rem;
  color: #2c3e50;
  font-size: 2rem;
}

.car-info {
  display: flex;
  flex-wrap: wrap;
  gap: 2rem;
  color: #7f8c8d;
}

.car-info span {
  font-size: 1rem;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-content h3 {
  margin: 0 0 0.5rem 0;
  color: #7f8c8d;
  font-size: 0.9rem;
  font-weight: 500;
}

.stat-value {
  margin: 0;
  font-size: 1.8rem;
  font-weight: bold;
  color: #2c3e50;
}

/* Section */
.section {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 1.5rem;
}

.section h2 {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
  font-size: 1.5rem;
}

/* KM List */
.km-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.km-badge {
  padding: 0.75rem 1.25rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.95rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

/* History Grid */
.history-grid,
.insight-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
}

.history-box,
.insight-box {
  background-color: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  border-left: 4px solid #3498db;
}

.history-box h3,
.insight-box h3 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.history-box ul,
.insight-box ul {
  margin: 0;
  padding-left: 1.5rem;
  max-height: 300px;
  overflow-y: auto;
}

.history-box li,
.insight-box li {
  margin-bottom: 0.5rem;
  color: #555;
  line-height: 1.5;
}

/* Insight Info */
.insight-info {
  color: #7f8c8d;
  margin-bottom: 1.5rem;
  font-size: 1.05rem;
}

/* Timeline */
.timeline {
  position: relative;
  padding-left: 2.5rem;
}

.timeline::before {
  content: '';
  position: absolute;
  left: 0.5rem;
  top: 0;
  bottom: 0;
  width: 3px;
  background: linear-gradient(to bottom, #3498db, #2ecc71);
}

.timeline-item {
  position: relative;
  margin-bottom: 2rem;
}

.timeline-item::before {
  content: '';
  position: absolute;
  left: -2.1rem;
  top: 0.5rem;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background-color: #3498db;
  border: 3px solid white;
  box-shadow: 0 0 0 2px #3498db;
}

.timeline-date {
  font-weight: bold;
  color: #3498db;
  margin-bottom: 0.75rem;
  font-size: 1.05rem;
}

.timeline-content {
  background-color: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  border-left: 3px solid #3498db;
}

.timeline-content h4 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
  font-size: 1.1rem;
}

.timeline-details {
  color: #555;
  line-height: 1.8;
}

.timeline-details > div {
  margin-bottom: 0.5rem;
}

.timeline-details strong {
  color: #2c3e50;
}

/* Responsive */
@media (max-width: 768px) {
  .chassis-detail-page {
    padding: 1rem;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .header-section h1 {
    font-size: 1.5rem;
  }

  .car-info {
    flex-direction: column;
    gap: 0.5rem;
  }

  .section {
    padding: 1rem;
  }

  .history-grid,
  .insight-grid {
    grid-template-columns: 1fr;
  }

  .timeline {
    padding-left: 2rem;
  }
}
</style>