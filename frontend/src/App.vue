<template>
  <div id="app">
    <!-- Navbar -->
    <nav class="navbar">
      <div class="nav-container">
        <div class="nav-brand">
          <router-link to="/">MyBengkel</router-link>
        </div>
        
        <ul class="nav-links">
          <li v-if="isLoggedIn">
  <router-link to="/dashboard">Dashboard</router-link>
</li>
<li v-if="isLoggedIn">
  <router-link to="/customers">Customers</router-link>
</li>
<li v-if="isLoggedIn">
  <router-link to="/analytics">Analytics</router-link>
</li>
<li v-if="isLoggedIn">
  <router-link to="/upload">Upload</router-link>
</li>
<!-- HAPUS BARIS INI -->
<!-- <li v-if="!isLoggedIn">
  <router-link to="/chassisdetail">Detail Chasis</router-link>
</li> -->
<li v-if="!isLoggedIn">
  <router-link to="/login">Login</router-link>
</li>

<li v-if="!isLoggedIn">
  <router-link to="/register">Register</router-link>
</li>
<li v-if="isLoggedIn">
  <a @click="handleLogout" class="logout-btn">Logout</a>
</li>
        </ul>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="container">
      <router-view />
    </main>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      isLoggedIn: false,
      userName: ''
    }
  },
  methods: {
    handleLogout() {
      this.isLoggedIn = false
      this.userName = ''
      localStorage.removeItem('token')
      localStorage.removeItem('userName')
      this.$router.push('/login')
    },
    checkAuth() {
      const token = localStorage.getItem('token')
      if (token) {
        this.isLoggedIn = true
        this.userName = localStorage.getItem('userName') || 'User'
      }
    }
  },
  mounted() {
    this.checkAuth()
  },
  watch: {
    $route() {
      this.checkAuth()
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background-color: #f5f5f5;
}

#app {
  min-height: 100vh;
}

/* Navbar Styles */
.navbar {
  background-color: #2c3e50;
  padding: 1rem 0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-brand a {
  color: white;
  text-decoration: none;
  font-size: 1.5rem;
  font-weight: bold;
}

.nav-links {
  list-style: none;
  display: flex;
  gap: 2rem;
  align-items: center;
}

.nav-links a {
  color: white;
  text-decoration: none;
  transition: color 0.3s;
}

.nav-links a:hover {
  color: #3498db;
}

.logout-btn {
  cursor: pointer;
}

.user-name {
  color: #ecf0f1;
}

/* Main Container */
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}
</style>