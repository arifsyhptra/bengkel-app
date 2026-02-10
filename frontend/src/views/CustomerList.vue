<template>
  <div class="customer-list-page">
    <h1>Customer List</h1>
    
    <!-- Search -->
    <div class="search-box">
      <input 
        v-model="searchQuery" 
        @input="handleSearch"
        type="text" 
        placeholder="Cari customer atau chassis..."
        class="search-input"
      />
    </div>
    
    <div v-if="loading" class="loading">Loading...</div>
    
    <div v-else-if="customers.length === 0" class="empty-state">
      Tidak ada data customer
    </div>
    
    <div v-else>
      <!-- Customer Table -->
      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>Customer Name</th>
              <th>Chassis</th>
              <th>Model ID</th>
              <th>KM</th>
              <th>Last Service</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="customer in customers" :key="customer.wo_id">
              <td><strong>{{ customer.cus_name }}</strong></td>
              <td>
                <!-- Klik chassis untuk lihat detail -->
                <a @click="viewChassisDetail(customer.chassis)" class="chassis-link">
                  {{ customer.chassis }}
                </a>
              </td>
              <td>{{ customer.mod_id }}</td>
              <td>{{ formatNumber(customer.km) }}</td>
              <td>{{ formatDate(customer.date_in) }}</td>
              <td>
                <button @click="viewChassisDetail(customer.chassis)" class="btn-detail">
                  Lihat Detail
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <!-- Pagination -->
      <div class="pagination">
        <button 
          @click="prevPage" 
          :disabled="page === 1"
          class="btn-page"
        >
          ← Previous
        </button>
        <span class="page-info">Page {{ page }}</span>
        <button 
          @click="nextPage" 
          :disabled="customers.length < limit"
          class="btn-page"
        >
          Next →
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CustomerList',
  data() {
    return {
      customers: [],
      loading: true,
      searchQuery: '',
      page: 1,
      limit: 20,
      apiUrl: 'http://localhost:8000'
    }
  },
  methods: {
    async fetchCustomers() {
      this.loading = true
      
      try {
        const params = new URLSearchParams({
          page: this.page,
          limit: this.limit,
          search: this.searchQuery,
          search_by: 'customer'
        })
        
        const response = await fetch(`${this.apiUrl}/admin/wo?${params}`)
        const data = await response.json()
        
        this.customers = data
      } catch (error) {
        console.error('Error:', error)
      } finally {
        this.loading = false
      }
    },
    
    handleSearch() {
      this.page = 1
      this.fetchCustomers()
    },
    
    prevPage() {
      if (this.page > 1) {
        this.page--
        this.fetchCustomers()
      }
    },
    
    nextPage() {
      this.page++
      this.fetchCustomers()
    },
    
    viewChassisDetail(chassis) {
      // Navigate ke ChassisDetail dengan parameter chassis
      this.$router.push(`/chassis/${chassis}`)
    },
    
    formatNumber(num) {
      if (!num) return '-'
      return num.toLocaleString('id-ID')
    },
    
    formatDate(date) {
      if (!date) return '-'
      return new Date(date).toLocaleDateString('id-ID')
    }
  },
  
  mounted() {
    this.fetchCustomers()
  }
}
</script>

<style scoped>
.customer-list-page {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

/* Search Box */
.search-box {
  margin-bottom: 2rem;
}

.search-input {
  width: 100%;
  max-width: 500px;
  padding: 0.75rem 1rem;
  font-size: 1rem;
  border: 2px solid #ecf0f1;
  border-radius: 8px;
  transition: border-color 0.2s;
}

.search-input:focus {
  outline: none;
  border-color: #3498db;
}

/* Loading & Empty */
.loading {
  text-align: center;
  padding: 3rem;
  color: #7f8c8d;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 8px;
  color: #7f8c8d;
}

/* Table */
.table-container {
  overflow-x: auto;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 1.5rem;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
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
}

.data-table tbody tr:hover {
  background-color: #f8f9fa;
}

/* Chassis Link */
.chassis-link {
  color: #3498db;
  text-decoration: none;
  font-weight: 600;
  cursor: pointer;
  transition: color 0.2s;
}

.chassis-link:hover {
  color: #2980b9;
  text-decoration: underline;
}

/* Buttons */
.btn-detail {
  padding: 0.5rem 1rem;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.2s;
}

.btn-detail:hover {
  background-color: #2980b9;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-page {
  padding: 0.75rem 1.5rem;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: background-color 0.2s;
}

.btn-page:hover:not(:disabled) {
  background-color: #2980b9;
}

.btn-page:disabled {
  background-color: #95a5a6;
  cursor: not-allowed;
}

.page-info {
  font-weight: 600;
  color: #2c3e50;
}

/* Responsive */
@media (max-width: 768px) {
  .data-table {
    font-size: 0.85rem;
  }

  .data-table th,
  .data-table td {
    padding: 0.5rem;
  }
}
</style>