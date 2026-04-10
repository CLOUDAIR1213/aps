document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((button) => button.classList.remove("active"));
        document.querySelectorAll(".tab-content").forEach((panel) => panel.classList.remove("active"));
        tab.classList.add("active");
        document.getElementById(`tab-${tab.dataset.tab}`).classList.add("active");
    });
});

function showToast(message, type = "success") {
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

function setStatus(message) {
    document.getElementById("statusBar").textContent = message;
}

function showLoading(container) {
    container.innerHTML = `<div class="loading"><div class="spinner"></div>加载中...</div>`;
}

function formatMinutes(minutes) {
    const hours = Math.floor(minutes / 60);
    const mins = Math.round(minutes % 60);
    return `${hours}h${mins > 0 ? `${mins}min` : ""}`;
}

function formatDate(dateStr) {
    if (!dateStr) {
        return "-";
    }
    const date = new Date(dateStr);
    return date.toLocaleDateString("zh-CN");
}

function statusBadge(status) {
    const map = {
        draft: ["草稿", "badge-draft"],
        confirmed: ["已确认", "badge-confirmed"],
        scheduled: ["已排产", "badge-scheduled"],
        completed: ["已完成", "badge-completed"],
    };
    const [label, cls] = map[status] || [status, "badge-draft"];
    return `<span class="badge ${cls}">${label}</span>`;
}

async function refreshAll() {
    setStatus("刷新数据中");
    try {
        await Promise.all([
            loadDashboard(),
            loadOrders(),
            loadMachines(),
            loadProcessDefs(),
            loadProcessRoutes(),
            loadScheduleResult(),
        ]);
        setStatus("就绪");
    } catch (error) {
        console.error(error);
        setStatus("连接失败");
        showToast("无法连接后端服务，请确认后端已启动", "error");
    }
}

async function loadDashboard() {
    try {
        const [orders, machines, schedule] = await Promise.all([
            API.getOrders(),
            API.getMachines(),
            API.getScheduleResult(),
        ]);

        const pendingCount = orders.reduce((sum, order) => {
            return sum + order.items.filter((item) => ["draft", "confirmed"].includes(item.status)).length;
        }, 0);

        document.getElementById("stat-orders").textContent = orders.length;
        document.getElementById("stat-pending").textContent = pendingCount;
        document.getElementById("stat-machines").textContent = machines.filter((machine) => machine.status === "active").length;
        document.getElementById("stat-schedule").textContent =
            schedule.operations && schedule.operations.length
                ? `${schedule.operations.length} 道工序`
                : "-";
    } catch (error) {
        console.error(error);
    }
}

document.getElementById("btnQuickSchedule").addEventListener("click", runScheduling);
document.getElementById("btnRunSchedule").addEventListener("click", runScheduling);
document.getElementById("btnRefreshData").addEventListener("click", refreshAll);

async function runScheduling() {
    const quickButton = document.getElementById("btnQuickSchedule");
    const scheduleButton = document.getElementById("btnRunSchedule");

    quickButton.disabled = true;
    scheduleButton.disabled = true;
    quickButton.textContent = "排产中...";
    scheduleButton.textContent = "排产中...";
    setStatus("正在执行排产优化");

    try {
        const result = await API.runSchedule(30);
        if (result.status === "success") {
            showToast(`排产完成，总完工时间 ${formatMinutes(result.makespan)}`);
        } else if (result.status === "no_data") {
            showToast("无可排产数据，请先创建订单并配置工艺路线", "info");
        } else {
            showToast(`排产失败: ${result.message}`, "error");
        }
    } catch (error) {
        showToast(`排产失败: ${error.message}`, "error");
    } finally {
        quickButton.disabled = false;
        scheduleButton.disabled = false;
        quickButton.textContent = "一键排产";
        scheduleButton.textContent = "重新排产";
        setStatus("就绪");
        await refreshAll();
    }
}

document.addEventListener("DOMContentLoaded", refreshAll);
