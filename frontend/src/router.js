import { createRouter, createWebHistory } from "vue-router";

import Login from "./views/Login.vue";
import Register from "./views/Register.vue";
import Dashboard from "./views/Dashboard.vue";
import CustomerList from "./views/CustomerList.vue";
import ChassisDetail from "./views/ChassisDetail.vue"; // HANYA SATU KALI
import Analytics from "./views/Analytics.vue";
import UploadExcel from "./views/UploadExcel.vue";

const routes = [
    { path: "/", redirect: "/dashboard" },
    { path: "/login", component: Login },
    { path: "/register", component: Register },
    { path: "/dashboard", component: Dashboard },
    { path: "/customers", component: CustomerList },
    { path: "/analytics", component: Analytics },
    { path: "/upload", component: UploadExcel },
    { path: "/chassis/:chassis", component: ChassisDetail } // Parameter route
];

export default createRouter({
    history: createWebHistory(),
    routes,
});