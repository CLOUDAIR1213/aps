let allOrders = [];
let editingOrderId = null;
let orderItems = [];

async function loadOrders() {
    try {
        allOrders = await API.getOrders();
        renderOrderTable();
    } catch (error) {
        console.error(error);
        showToast("加载订单失败: " + error.message, "error");
    }
}

function renderOrderTable() {
    const tbody = document.getElementById("orderTableBody");
    if (!allOrders.length) {
        tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--text-muted);padding:30px">暂无订单数据</td></tr>`;
        return;
    }

    tbody.innerHTML = allOrders.map((order) => `
        <tr>
            <td><strong>${order.name}</strong></td>
            <td>${order.customer}</td>
            <td>${"★".repeat(order.priority)}</td>
            <td>${statusBadge(order.status)}</td>
            <td>${order.items.length}</td>
            <td>${formatDate(order.created_at)}</td>
            <td>
                <button class="btn btn-text btn-sm" onclick="openEditOrder(${order.id})">编辑</button>
                <button class="btn btn-text btn-sm" style="color:var(--danger)" onclick="deleteOrderById(${order.id})">删除</button>
            </td>
        </tr>
    `).join("");
}

function openNewOrder() {
    editingOrderId = null;
    orderItems = [];
    document.getElementById("orderModalTitle").textContent = "新建订单";
    document.getElementById("orderId").value = "";
    document.getElementById("orderName").value = "";
    document.getElementById("orderCustomer").value = "";
    document.getElementById("orderPriority").value = 1;
    renderOrderItems();
    document.getElementById("orderFormModal").classList.add("show");
}

function openEditOrder(id) {
    const order = allOrders.find((item) => item.id === id);
    if (!order) {
        return;
    }

    editingOrderId = id;
    orderItems = order.items.map((item) => ({
        id: item.id,
        name: item.name,
        quantity: item.quantity,
        deadline: item.deadline ? String(item.deadline).slice(0, 10) : "",
        material: item.material || "",
    }));

    document.getElementById("orderModalTitle").textContent = "编辑订单";
    document.getElementById("orderId").value = id;
    document.getElementById("orderName").value = order.name;
    document.getElementById("orderCustomer").value = order.customer;
    document.getElementById("orderPriority").value = order.priority;
    renderOrderItems();
    document.getElementById("orderFormModal").classList.add("show");
}

function renderOrderItems() {
    const container = document.getElementById("orderItemsContainer");
    if (!orderItems.length) {
        container.innerHTML = `<p style="color:var(--text-muted);font-size:13px;padding:16px;text-align:center">暂无工单，请点击“添加工单”</p>`;
        return;
    }

    container.innerHTML = orderItems.map((item, index) => `
        <div class="order-item-card">
            <div class="item-header">
                <h4>工单 #${index + 1}</h4>
                <button class="btn btn-text btn-sm" style="color:var(--danger)" onclick="removeOrderItem(${index})">删除</button>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>零件名称</label>
                    <input type="text" value="${item.name}" onchange="orderItems[${index}].name=this.value">
                </div>
                <div class="form-group">
                    <label>数量</label>
                    <input type="number" value="${item.quantity}" min="1" onchange="orderItems[${index}].quantity=parseInt(this.value, 10)">
                </div>
                <div class="form-group">
                    <label>材质</label>
                    <input type="text" value="${item.material}" onchange="orderItems[${index}].material=this.value">
                </div>
                <div class="form-group">
                    <label>交期</label>
                    <input type="date" value="${item.deadline}" onchange="orderItems[${index}].deadline=this.value">
                </div>
            </div>
        </div>
    `).join("");
}

function addOrderItemForm(event) {
    if (event) {
        event.preventDefault();
    }
    orderItems.push({ id: null, name: "", quantity: 1, deadline: "", material: "" });
    renderOrderItems();
}

function removeOrderItem(index) {
    orderItems.splice(index, 1);
    renderOrderItems();
}

async function saveOrder() {
    const name = document.getElementById("orderName").value.trim();
    const customer = document.getElementById("orderCustomer").value.trim();
    const priority = parseInt(document.getElementById("orderPriority").value, 10);

    if (!name || !customer) {
        showToast("请填写订单名称和客户", "error");
        return;
    }

    try {
        if (editingOrderId) {
            await API.updateOrder(editingOrderId, { name, customer, priority });
        } else {
            const items = orderItems.map((item) => ({
                name: (item.name || "").trim() || "未命名零件",
                quantity: Number.isFinite(item.quantity) ? item.quantity : 1,
                deadline: item.deadline || null,
                material: (item.material || "").trim() || null,
            }));
            await API.createOrder({ name, customer, priority, items });
        }

        document.getElementById("orderFormModal").classList.remove("show");
        showToast("订单已保存");
        await loadOrders();
        await loadDashboard();
    } catch (error) {
        showToast("保存失败: " + error.message, "error");
    }
}

async function deleteOrderById(id) {
    if (!confirm("确定删除此订单？关联的工单和工艺路线也将被删除。")) {
        return;
    }

    try {
        await API.deleteOrder(id);
        showToast("订单已删除");
        await loadOrders();
        await loadDashboard();
    } catch (error) {
        showToast("删除失败: " + error.message, "error");
    }
}

document.getElementById("btnNewOrder").addEventListener("click", openNewOrder);
document.getElementById("btnAddItem").addEventListener("click", addOrderItemForm);
document.getElementById("btnSaveOrder").addEventListener("click", (event) => {
    event.preventDefault();
    saveOrder();
});

document.querySelectorAll(".modal-close").forEach((button) => {
    button.addEventListener("click", () => {
        document.getElementById("orderFormModal").classList.remove("show");
    });
});
