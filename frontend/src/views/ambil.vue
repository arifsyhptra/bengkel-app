<template>
  <div>
    <h2>Hasil 1 + 1 dari Python (FastAPI):</h2>

    <div v-if="loading">Mengambil data...</div>
    <div v-else>{{ result }}</div>

    <button @click="fetchData">Refresh</button>
  </div>
</template>

<script>
export default {
  data() {
    return {
      result: null,
      loading: false
    }
  },
  methods: {
    async fetchData() {
      this.loading = true
      const res = await fetch("/api/add")  // ← lewat PROXY
      const data = await res.json()
      this.result = data.result
      this.loading = false
    }
  },
  mounted() {
    this.fetchData()
  }
}
</script>
