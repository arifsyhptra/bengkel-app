<template>
  <div class="upload-page">
    <h1>Upload Excel Data</h1>
    
    <div class="upload-section">
      <div class="upload-card">
        <h2>Import Work Order dari Excel</h2>
        <p class="info-text">
          Upload file Excel (.xlsx) dengan kolom yang sesuai untuk import work order
        </p>
        
        <div class="file-input-wrapper">
          <input 
            type="file" 
            ref="fileInput"
            @change="handleFileSelect"
            accept=".xlsx,.xls"
            id="file-upload"
            class="file-input"
          />
          <label for="file-upload" class="file-label">
            📁 Pilih File Excel
          </label>
          <span v-if="selectedFile" class="file-name">
            {{ selectedFile.name }}
          </span>
        </div>
        
        <div v-if="uploadStatus" :class="'status-message ' + uploadStatus.type">
          {{ uploadStatus.message }}
        </div>
        
        <div v-if="uploadResult" class="result-box">
          <h3>Hasil Upload:</h3>
          <p><strong>Berhasil diinsert:</strong> {{ uploadResult.inserted }}</p>
          <p><strong>Duplikat (diskip):</strong> {{ uploadResult.skipped_duplicate }}</p>
        </div>
        
        <button 
          @click="uploadFile"
          :disabled="!selectedFile || uploading"
          class="btn-upload"
        >
          {{ uploading ? 'Uploading...' : 'Upload File' }}
        </button>
      </div>
      
      <div class="info-card">
        <h3>Format File Excel</h3>
        <p>File Excel harus memiliki kolom-kolom berikut:</p>
        <ul class="column-list">
          <li>wo_id</li>
          <li>chassis</li>
          <li>gro_id, mod_id, mgt_id, typ_id</li>
          <li>cha_remark, engine</li>
          <li>car_id, ref_id, inv_id</li>
          <li>date_in, date_end, date_out, date_inv</li>
          <li>cus_id, km, cus_name</li>
          <li>frontman, mechanic, teamleader, finalchecker</li>
          <li>remark, stat_cancel</li>
        </ul>
        
        <div class="warning-box">
          ⚠️ Data dengan wo_id yang sudah ada akan diskip (tidak duplikat)
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UploadExcel',
  data() {
    return {
      selectedFile: null,
      uploading: false,
      uploadStatus: null,
      uploadResult: null
    }
  },
  methods: {
    handleFileSelect(event) {
      const file = event.target.files[0]
      if (file) {
        this.selectedFile = file
        this.uploadStatus = null
        this.uploadResult = null
      }
    },
    
    async uploadFile() {
      if (!this.selectedFile) return
      
      this.uploading = true
      this.uploadStatus = null
      this.uploadResult = null
      
      const formData = new FormData()
      formData.append('file', this.selectedFile)
      
      try {
        const response = await fetch('http://localhost:8000/create-transaction', {
          method: 'POST',
          body: formData
        })
        
        const data = await response.json()
        
        if (response.ok) {
          this.uploadStatus = {
            type: 'success',
            message: 'Upload berhasil! ✅'
          }
          this.uploadResult = data
          
          // Reset file input
          this.$refs.fileInput.value = ''
          this.selectedFile = null
        } else {
          this.uploadStatus = {
            type: 'error',
            message: `Error: ${data.detail || 'Upload gagal'}`
          }
        }
      } catch (error) {
        this.uploadStatus = {
          type: 'error',
          message: `Error: ${error.message}`
        }
      } finally {
        this.uploading = false
      }
    }
  }
}
</script>

<style scoped>
.upload-page {
  padding: 20px;
}

h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.upload-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
}

@media (max-width: 768px) {
  .upload-section {
    grid-template-columns: 1fr;
  }
}

.upload-card,
.info-card {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.upload-card h2 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
}

.info-text {
  color: #7f8c8d;
  margin-bottom: 2rem;
}

.file-input-wrapper {
  margin-bottom: 1.5rem;
}

.file-input {
  display: none;
}

.file-label {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  background-color: #ecf0f1;
  color: #2c3e50;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.file-label:hover {
  background-color: #bdc3c7;
}

.file-name {
  margin-left: 1rem;
  color: #2c3e50;
  font-weight: 500;
}

.status-message {
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.status-message.success {
  background-color: #d5f4e6;
  color: #27ae60;
}

.status-message.error {
  background-color: #fadbd8;
  color: #e74c3c;
}

.result-box {
  background-color: #f8f9fa;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.result-box h3 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
}

.result-box p {
  margin: 0.25rem 0;
  color: #555;
}

.btn-upload {
  width: 100%;
  padding: 0.75rem;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s;
}

.btn-upload:hover:not(:disabled) {
  background-color: #2980b9;
}

.btn-upload:disabled {
  background-color: #95a5a6;
  cursor: not-allowed;
}

.info-card h3 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
}

.column-list {
  padding-left: 1.5rem;
  color: #555;
}

.column-list li {
  margin-bottom: 0.25rem;
}

.warning-box {
  margin-top: 1.5rem;
  padding: 1rem;
  background-color: #fcf3cf;
  border-left: 4px solid #f39c12;
  border-radius: 4px;
  color: #856404;
}
</style>