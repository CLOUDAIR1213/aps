const API_BASE = "http://localhost:8000";

async function apiFetch(path, options = {}) {
    const url = `${API_BASE}${path}`;
    const config = {
        headers: { "Content-Type": "application/json" },
        ...options,
    };
    if (options.body && typeof options.body === "object") {
        config.body = JSON.stringify(options.body);
    }
    const res = await fetch(url, config);
    if (res.status === 204) return null;
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "Request failed" }));
        throw new Error(err.detail || "Request failed");
    }
    return res.json();
}

const API = {
    // Orders
    getOrders: () => apiFetch("/api/orders"),
    getOrder: (id) => apiFetch(`/api/orders/${id}`),
    createOrder: (data) => apiFetch("/api/orders", { method: "POST", body: data }),
    updateOrder: (id, data) => apiFetch(`/api/orders/${id}`, { method: "PUT", body: data }),
    deleteOrder: (id) => apiFetch(`/api/orders/${id}`, { method: "DELETE" }),
    addOrderItem: (orderId, data) => apiFetch(`/api/orders/${orderId}/items`, { method: "POST", body: data }),
    updateOrderItem: (itemId, data) => apiFetch(`/api/orders/items/${itemId}`, { method: "PUT", body: data }),
    deleteOrderItem: (itemId) => apiFetch(`/api/orders/items/${itemId}`, { method: "DELETE" }),

    // Machines
    getMachines: () => apiFetch("/api/machines"),
    createMachine: (data) => apiFetch("/api/machines", { method: "POST", body: data }),
    updateMachine: (id, data) => apiFetch(`/api/machines/${id}`, { method: "PUT", body: data }),
    deleteMachine: (id) => apiFetch(`/api/machines/${id}`, { method: "DELETE" }),

    // Processes
    getProcessDefs: () => apiFetch("/api/process-defs"),
    createProcessDef: (data) => apiFetch("/api/process-defs", { method: "POST", body: data }),
    deleteProcessDef: (id) => apiFetch(`/api/process-defs/${id}`, { method: "DELETE" }),
    createProcessRoute: (data) => apiFetch("/api/process-routes", { method: "POST", body: data }),
    deleteProcessRoute: (id) => apiFetch(`/api/process-routes/${id}`, { method: "DELETE" }),

    // Scheduling
    runSchedule: (timeout = 30) => apiFetch(`/api/schedule/run?timeout=${timeout}`, { method: "POST" }),
    getScheduleResult: () => apiFetch("/api/schedule/result"),
};
