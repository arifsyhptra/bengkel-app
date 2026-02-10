<template>
  <div class="analytics-page">
    <h1>Analytics Dashboard</h1>

    <!-- Summary Cards -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">📊</div>
        <div class="stat-content">
          <h3>Total WO</h3>
          <p class="stat-value">{{ formatNumber(totalWO) }}</p>
        </div>
      </div>
      
      <div class="stat-card urgent">
        <div class="stat-icon">⚠️</div>
        <div class="stat-content">
          <h3>Service Urgent</h3>
          <p class="stat-value">{{ urgentCount }}</p>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">👥</div>
        <div class="stat-content">
          <h3>Total Customer</h3>
          <p class="stat-value">{{ totalCustomers }}</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon">🔧</div>
        <div class="stat-content">
          <h3>Avg Service/Customer</h3>
          <p class="stat-value">{{ avgServicePerCustomer }}</p>
        </div>
      </div>
    </div>

    <!-- Service Terdekat -->
    <div class="section">
      <div class="section-header">
        <h2>🚗 Service Terdekat (Top 10)</h2>
      </div>
      
      <div v-if="loading" class="loading">Loading...</div>
      
      <div v-else-if="error" class="error-message">
        <p>{{ error }}</p>
        <button @click="fetchAllData" class="retry-btn">Coba Lagi</button>
      </div>
      
      <div v-else-if="forecast.length === 0" class="empty-state">
        Tidak ada data service terdekat
      </div>
      
      <div v-else class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>WO ID</th>
              <th>Chassis</th>
              <th>Customer</th>
              <th>KM Sekarang</th>
              <th>Service Berikutnya</th>
              <th>Estimasi Hari</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in forecast" :key="item.wo_id">
              <td>{{ item.wo_id }}</td>
              <td>{{ item.chassis }}</td>
              <td>{{ item.cus_name }}</td>
              <td>{{ formatNumber(item.km_sekarang) }}</td>
              <td>{{ formatNumber(item.km_service_berikutnya) }}</td>
              <td>{{ item.estimasi_hari }} hari</td>
              <td>
                <span :class="'badge badge-' + item.status.toLowerCase()">
                  {{ item.status }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Top 10 Customers - Pareto Analysis -->
    <div class="section">
      <div class="section-header">
        <h2>👑 Top 10 Customers </h2>
      </div>
      
      <div v-if="loadingCustomers" class="loading">Loading customers data...</div>
      
      <div v-else-if="topCustomers.length === 0" class="empty-state">
        Tidak ada data customer
      </div>
      
      <div v-else>
        <!-- Pareto Chart -->
        <div class="chart-container">
          <canvas ref="paretoChart"></canvas>
        </div>

        <!-- Customer Table -->
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>Rank</th>
                <th>Customer</th>
                <th>Total Service</th>
                <th>Percentage</th>
                <th>Cumulative %</th>
          
              </tr>
            </thead>
            <tbody>
              <tr v-for="(customer, index) in topCustomers" :key="customer.cus_name">
                <td><span class="rank">{{ index + 1 }}</span></td>
                <td><strong>{{ customer.cus_name }}</strong></td>
                <td>{{ formatNumber(customer.total_service) }}</td>
                <td>{{ customer.percentage.toFixed(1) }}%</td>
                <td>{{ customer.cumulative.toFixed(1) }}%</td>
                <td>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Customer Segmentation -->
    <div class="section">
      <div class="section-header">
        <h2>📈 Customer Segmentation</h2>
        </div>
      <div v-if="loadingSegments" class="loading">Loading segmentation data...</div>
      <div v-else-if="segments.length === 0" class="empty-state">
        Tidak ada data segmentasi
      </div>
      <div v-else>
        <!-- Segment Chart -->
       
        <!-- Segment Cards -->
        <div class="segment-grid">
          <div v-for="segment in segments" :key="segment.segment" class="segment-card">
            <h3>{{ segment.segment }}</h3>
            <div class="segment-stats">
              <div class="segment-stat">
                <span class="label">Customers</span>
                <span class="value">{{ formatNumber(segment.jumlah_customer) }}</span>
              </div>
              <div class="segment-stat">
                <span class="label">Total WO</span>
                <span class="value">{{ formatNumber(segment.total_wo) }}</span>
              </div>
              <div class="segment-stat">
                <span class="label">Avg WO/Customer</span>
                <span class="value">{{ (segment.total_wo / segment.jumlah_customer).toFixed(1) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Status Distribution -->
    <div class="section">
      <div class="section-header">
        <h2>⏰ Status Distribution</h2>
        <p class="subtitle">Distribusi status service berdasarkan estimasi hari</p>
      </div>
      
      <div v-if="!loading" class="chart-container">
        <canvas ref="statusChart"></canvas>
      </div>
    </div>

  </div>
</template>

<script>
import Chart from 'chart.js/auto'

export default {
  name: 'Analytics',
  data() {
    return {
      forecast: [],
      topCustomers: [],
      segments: [],
      loading: true,
      loadingCustomers: true,
      loadingSegments: true,
      error: null,
      totalWO: 0,
      urgentCount: 0,
      totalCustomers: 0,
      avgServicePerCustomer: 0,
      apiUrl: 'http://localhost:8000',
      charts: {
        pareto: null,
        segment: null,
        status: null
      }
    }
  },
  methods: {
    async fetchAllData() {
      await Promise.all([
        this.fetchForecast(),
        this.fetchCustomerData(),
        this.fetchSegmentData()
      ])
    },

    async fetchForecast() {
      this.loading = true
      this.error = null
      
      try {
        const response = await fetch(`${this.apiUrl}/admin/forecast`)
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        const data = await response.json()
        
        if (!Array.isArray(data)) {
          throw new Error('Data format tidak valid')
        }
        
        this.forecast = data.slice(0, 10)
        this.totalWO = data.length
        this.urgentCount = data.filter(item => item.status === 'URGENT').length
        
        // Create status chart
        this.$nextTick(() => {
          this.createStatusChart(data)
        })
        
      } catch (error) {
        console.error('Error fetching forecast:', error)
        this.error = `Gagal mengambil data forecast: ${error.message}`
      } finally {
        this.loading = false
      }
    },

    async fetchCustomerData() {
      this.loadingCustomers = true
      
      try {
        const response = await fetch(`${this.apiUrl}/admin/insight/customer-all`)
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        const data = await response.json()
        
        if (!Array.isArray(data)) {
          throw new Error('Data format tidak valid')
        }
        
        // Calculate totals
        const totalServices = data.reduce((sum, c) => sum + c.total_service, 0)
        this.totalCustomers = data.length
        this.avgServicePerCustomer = this.totalCustomers > 0 
          ? (totalServices / this.totalCustomers).toFixed(1) 
          : 0
        
        // Get top 10 and calculate percentages
        const top10 = data.slice(0, 10)
        let cumulative = 0
        
        this.topCustomers = top10.map(customer => {
          const percentage = (customer.total_service / totalServices) * 100
          cumulative += percentage
          
          let category = 'Normal'
          if (cumulative <= 80) {
            category = 'Vital (80%)'
          } else if (cumulative <= 95) {
            category = 'Important (15%)'
          } else {
            category = 'Trivial (5%)'
          }
          
          return {
            ...customer,
            percentage,
            cumulative,
            category
          }
        })
        
        // Create Pareto chart
        this.$nextTick(() => {
          this.createParetoChart()
        })
        
      } catch (error) {
        console.error('Error fetching customer data:', error)
      } finally {
        this.loadingCustomers = false
      }
    },

    async fetchSegmentData() {
      this.loadingSegments = true
      
      try {
        const response = await fetch(`${this.apiUrl}/admin/insight/segment-summary`)
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        const data = await response.json()
        
        if (!Array.isArray(data)) {
          throw new Error('Data format tidak valid')
        }
        
        this.segments = data
        
        // Create segment chart
        this.$nextTick(() => {
          this.createSegmentChart()
        })
        
      } catch (error) {
        console.error('Error fetching segment data:', error)
      } finally {
        this.loadingSegments = false
      }
    },

    createParetoChart() {
      if (this.charts.pareto) {
        this.charts.pareto.destroy()
      }

      const ctx = this.$refs.paretoChart
      if (!ctx) return

      const labels = this.topCustomers.map(c => c.cus_name)
      const serviceData = this.topCustomers.map(c => c.total_service)
      const cumulativeData = this.topCustomers.map(c => c.cumulative)

      this.charts.pareto = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [
            {
              label: 'Total Service',
              data: serviceData,
              backgroundColor: 'rgba(52, 152, 219, 0.7)',
              borderColor: 'rgba(52, 152, 219, 1)',
              borderWidth: 1,
              yAxisID: 'y'
            },
            {
              label: 'Cumulative %',
              data: cumulativeData,
              type: 'line',
              borderColor: 'rgba(231, 76, 60, 1)',
              backgroundColor: 'rgba(231, 76, 60, 0.1)',
              borderWidth: 2,
              yAxisID: 'y1',
              tension: 0.4
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: {
            mode: 'index',
            intersect: false
          },
          plugins: {
            title: {
              display: true,
              text: 'Pareto Chart - Top 10 Customers'
            },
            legend: {
              display: true
            }
          },
          scales: {
            y: {
              type: 'linear',
              display: true,
              position: 'left',
              title: {
                display: true,
                text: 'Total Service'
              }
            },
            y1: {
              type: 'linear',
              display: true,
              position: 'right',
              min: 0,
              max: 100,
              title: {
                display: true,
                text: 'Cumulative %'
              },
              grid: {
                drawOnChartArea: false
              }
            }
          }
        }
      })
    },

    createSegmentChart() {
      if (this.charts.segment) {
        this.charts.segment.destroy()
      }

      const ctx = this.$refs.segmentChart
      if (!ctx) return

      const labels = this.segments.map(s => s.segment)
      const customerData = this.segments.map(s => s.jumlah_customer)
      const woData = this.segments.map(s => s.total_wo)

      const colors = {
        'Fleet': 'rgba(155, 89, 182, 0.7)',
        'Loyal': 'rgba(52, 152, 219, 0.7)',
        'Regular': 'rgba(46, 204, 113, 0.7)',
        'Occasional': 'rgba(241, 196, 15, 0.7)',
        'One-time': 'rgba(149, 165, 166, 0.7)'
      }

      this.charts.segment = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: labels,
          datasets: [
            {
              label: 'Number of Customers',
              data: customerData,
              backgroundColor: labels.map(l => colors[l] || 'rgba(149, 165, 166, 0.7)'),
              borderWidth: 2,
              borderColor: '#fff'
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            title: {
              display: true,
              text: 'Customer Distribution by Segment'
            },
            legend: {
              display: true,
              position: 'right'
            },
            tooltip: {
              callbacks: {
                label: function(context) {
                  const label = context.label || ''
                  const value = context.parsed || 0
                  const segment = context.chart.data.labels[context.dataIndex]
                  const idx = labels.indexOf(segment)
                  const totalWo = woData[idx]
                  return [
                    `${label}: ${value} customers`,
                    `Total WO: ${totalWo}`
                  ]
                }
              }
            }
          }
        }
      })
    },

    createStatusChart(data) {
      if (this.charts.status) {
        this.charts.status.destroy()
      }

      const ctx = this.$refs.statusChart
      if (!ctx) return

      const statusCount = {
        'URGENT': 0,
        'WASPADA': 0,
        'NORMAL': 0
      }

      data.forEach(item => {
        if (statusCount.hasOwnProperty(item.status)) {
          statusCount[item.status]++
        }
      })

      this.charts.status = new Chart(ctx, {
        type: 'pie',
        data: {
          labels: ['Urgent', 'Waspada', 'Normal'],
          datasets: [{
            data: [statusCount.URGENT, statusCount.WASPADA, statusCount.NORMAL],
            backgroundColor: [
              'rgba(231, 76, 60, 0.7)',
              'rgba(243, 156, 18, 0.7)',
              'rgba(46, 204, 113, 0.7)'
            ],
            borderColor: [
              'rgba(231, 76, 60, 1)',
              'rgba(243, 156, 18, 1)',
              'rgba(46, 204, 113, 1)'
            ],
            borderWidth: 2
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            title: {
              display: true,
              text: 'Service Status Distribution'
            },
            legend: {
              display: true,
              position: 'bottom'
            }
          }
        }
      })
    },
    
    formatNumber(num) {
      if (!num) return '-'
      return num.toLocaleString('id-ID')
    }
  },
  
  mounted() {
    this.fetchAllData()
  },

  beforeUnmount() {
    // Cleanup charts
    Object.values(this.charts).forEach(chart => {
      if (chart) chart.destroy()
    })
  }
}
</script>

<style scoped>
.analytics-page {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
  font-size: 2rem;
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

.stat-card.urgent {
  border-left: 4px solid #e74c3c;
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
  font-size: 2rem;
  font-weight: bold;
  color: #2c3e50;
}

/* Section */
.section {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 2rem;
}

.section-header {
  margin-bottom: 1.5rem;
}

.section-header h2 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
  font-size: 1.5rem;
}

.subtitle {
  margin: 0;
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* States */
.loading {
  text-align: center;
  padding: 3rem;
  color: #7f8c8d;
  font-size: 1.1rem;
}

.error-message {
  text-align: center;
  padding: 2rem;
  color: #e74c3c;
}

.retry-btn {
  margin-top: 1rem;
  padding: 0.75rem 1.5rem;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: background-color 0.2s;
}

.retry-btn:hover {
  background-color: #2980b9;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  color: #7f8c8d;
}

/* Tables */
.table-container {
  overflow-x: auto;
  margin-top: 1.5rem;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.95rem;
}

.data-table th,
.data-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #ecf0f1;
}

.data-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #2c3e50;
  position: sticky;
  top: 0;
}

.data-table tbody tr:hover {
  background-color: #f8f9fa;
}

.rank {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 50%;
  font-weight: bold;
  font-size: 0.9rem;
}

/* Badges */
.badge {
  padding: 0.35rem 0.85rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
  display: inline-block;
}

.badge-urgent {
  background-color: #fadbd8;
  color: #e74c3c;
}

.badge-waspada {
  background-color: #fcf3cf;
  color: #f39c12;
}

.badge-normal {
  background-color: #d5f4e6;
  color: #27ae60;
}

.badge-vital {
  background-color: #d5f4e6;
  color: #27ae60;
}

.badge-important {
  background-color: #fcf3cf;
  color: #f39c12;
}

.badge-trivial {
  background-color: #ecf0f1;
  color: #7f8c8d;
}

.badge-fleet {
  background-color: #e8daef;
  color: #8e44ad;
}

.badge-loyal {
  background-color: #d6eaf8;
  color: #2980b9;
}

.badge-regular {
  background-color: #d5f4e6;
  color: #27ae60;
}

.badge-occasional {
  background-color: #fcf3cf;
  color: #f39c12;
}

.badge-one-time {
  background-color: #ecf0f1;
  color: #7f8c8d;
}

/* Charts */
.chart-container {
  position: relative;
  height: 400px;
  margin: 2rem 0;
}

/* Segment Grid */
.segment-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-top: 2rem;
}

.segment-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

.segment-card:nth-child(1) {
  background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%);
}

.segment-card:nth-child(2) {
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
}

.segment-card:nth-child(3) {
  background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
}

.segment-card:nth-child(4) {
  background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
}

.segment-card:nth-child(5) {
  background: linear-gradient(135deg, #95a5a6 0%, #7f8c8d 100%);
}

.segment-card h3 {
  margin: 0 0 1rem 0;
  font-size: 1.2rem;
}

.segment-stats {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.segment-stat {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.segment-stat .label {
  font-size: 0.85rem;
  opacity: 0.9;
}

.segment-stat .value {
  font-size: 1.5rem;
  font-weight: bold;
}

/* Responsive */
@media (max-width: 768px) {
  .analytics-page {
    padding: 1rem;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .section {
    padding: 1rem;
  }

  .chart-container {
    height: 300px;
  }

  .data-table {
    font-size: 0.85rem;
  }

  .data-table th,
  .data-table td {
    padding: 0.5rem;
  }
}
</style>