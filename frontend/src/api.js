// src/api.js
import axios from 'axios';

const api = axios.create({
    baseURL: 'http://127.0.0.1:8000',
});

// Automatically attach JWT token to every request
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Auto-refresh token on 401
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        if (error.response?.status === 401) {
            const refresh = localStorage.getItem('refresh_token');
            if (refresh) {
                const res = await axios.post('http://127.0.0.1:8000/api/users/token/refresh/', { refresh });
                localStorage.setItem('access_token', res.data.access);
                error.config.headers.Authorization = `Bearer ${res.data.access}`;
                return axios(error.config);
            }
        }
        return Promise.reject(error);
    }
);

export default api;