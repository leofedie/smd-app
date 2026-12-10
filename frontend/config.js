// Use the local API during development and nginx inside Docker.
const API_BASE = window.location.port === "5500"
    ? "http://127.0.0.1:8080/api"
    : "/api";