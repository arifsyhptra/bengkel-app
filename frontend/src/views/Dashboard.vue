<template>
  <div class="home-page">

    <!-- Header -->
    <div class="welcome-section">
      <h1>Welcome Back 👋</h1>
      <p class="date-text">{{ currentDate }}</p>
    </div>

    <!-- Stats -->
    <div class="stats-grid">
      <div class="stat-card">
        <h3>WO Today</h3>
        <p class="stat-value">-</p>
      </div>

      <div class="stat-card">
        <h3>Urgent</h3>
        <p class="stat-value urgent">-</p>
      </div>

      <div class="stat-card">
        <h3>Customer hari ini</h3>
        <p class="stat-value">-</p>
      </div>
    </div>

    <!-- Service Alert -->
    <div class="section">
      <h2>⚠ Service Terdekat</h2>
      <div v-if="loading" class="loading">Loading...</div>

      <table v-else class="data-table">
        <thead>
          <tr>
            <th>Customer</th>
            <th>KM Sekarang</th>
            <th>Next Service</th>
            <th>Estimasi</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="item in forecast.slice(0,5)" :key="item.wo_id">
            <td>{{ item.cus_name }}</td>
            <td>{{ item.km_sekarang }}</td>
            <td>{{ item.km_service_berikutnya }}</td>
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
</template>

<script>
export default {
  name: 'Home',
  data() {
    return {
      forecast: [],
      loading: true,
      totalWO: 0,
      urgentCount: 0,
      totalCustomers: 0,
      currentDate: ''
    }
  },
  methods: {
    async fetchData() {
      this.loading = true

      try {
        const response = await fetch('http://localhost:8000/admin/forecast')
        const data = await response.json()

        this.forecast = data
        this.totalWO = data.length
        this.urgentCount = data.filter(item => item.status === 'URGENT').length

        const customers = new Set(data.map(item => item.cus_name))
        this.totalCustomers = customers.size

      } catch (error) {
        console.error('Error fetching data:', error)
      } finally {
        this.loading = false
      }
    },

    getCurrentDate() {
      const today = new Date()
      this.currentDate = today.toDateString()
    }
  },

  mounted() {
    this.fetchData()
    this.getCurrentDate()
  }
}
</script>

<style scoped>
.home-page {
  padding: 20px;
}

.welcome-section {
  margin-bottom: 2rem;
}

.welcome-section h1 {
  margin: 0;
  color: #2c3e50;
}

.date-text {
  color: #7f8c8d;
  margin-top: 0.5rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.08);
}

.stat-card h3 {
  margin: 0 0 0.5rem 0;
  font-size: 0.9rem;
  color: #7f8c8d;
}

.stat-value {
  margin: 0;
  font-size: 2rem;
  font-weight: bold;
  color: #2c3e50;
}

.stat-value.urgent {
  color: #e74c3c;
}

.section {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.08);
}

.section h2 {
  margin-bottom: 1rem;
  color: #2c3e50;
}

.loading {
  text-align: center;
  padding: 2rem;
  color: #7f8c8d;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 0.75rem;
  border-bottom: 1px solid #ecf0f1;
}

.data-table th {
  background: #f8f9fa;
  font-weight: 600;
}

.badge {
  padding: 0.3rem 0.8rem;
  border-radius: 12px;
  font-size: 0.8rem;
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
</style>
