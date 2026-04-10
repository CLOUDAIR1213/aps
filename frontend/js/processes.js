let processDefs = [];
let cachedOrders = [];
let cachedMachines = [];

async function loadProcessDefs() {
    try {
        processDefs = await API.getProcessDefs();
        renderProcessDefTable();
        await updateRouteDropdowns();
    } catch (error) {
        console.error(error);
        showToast("加载工艺定义失败: " + error.message, "error");
    }
}

function renderProcessDefTable() {
    const tbody = document.getElementById("processDefTableBody");
    if (!processDefs.length) {
        tbody.innerHTML = `<tr><td colspan="3" style="text-align:center;color:var(--text-muted);padding:30px">暂无工艺定义</td></tr>`;
        return;
    }

    tbody.innerHTML = processDefs.map((process) => `
        <tr>
            <td><strong>${process.name}</strong></td>
            <td>${process.description || "-"}</td>
            <td>
                <button class="btn btn-text btn-sm" style="color:var(--danger)" onclick="deleteProcessDefById(${process.id})">删除</button>
            </td>
        </tr>
    `).join("");
}

async function deleteProcessDefById(id) {
    if (!confirm("确定删除此工艺定义吗？")) {
        return;
    }

    try {
        await API.deleteProcessDef(id);
        showToast("工艺定义已删除");
        await loadProcessDefs();
    } catch (error) {
        showToast("删除失败: " + error.message, "error");
    }
}

document.getElementById("btnNewProcessDef").addEventListener("click", async () => {
    const name = prompt("工艺名称，例如 CNC车削、铣削、磨削");
    if (!name) {
        return;
    }

    const description = prompt("工艺描述，可选") || "";

    try {
        await API.createProcessDef({ name, description });
        showToast("工艺类型已添加");
        await loadProcessDefs();
    } catch (error) {
        showToast("添加失败: " + error.message, "error");
    }
});

async function loadProcessRoutes() {
    try {
        cachedOrders = await API.getOrders();
        renderRouteTablePlaceholder();
    } catch (error) {
        console.error(error);
    }
}

async function updateRouteDropdowns() {
    const itemSelect = document.getElementById("routeItem");
    const processSelect = document.getElementById("routeProcess");
    const machineDiv = document.getElementById("routeMachines");

    try {
        cachedOrders = await API.getOrders();
    } catch (error) {
        cachedOrders = [];
    }

    const items = [];
    cachedOrders.forEach((order) => {
        order.items.forEach((item) => {
            items.push({
                value: item.id,
                label: `${order.name} - ${item.name} ×${item.quantity}`,
            });
        });
    });

    itemSelect.innerHTML = items.length
        ? items.map((item) => `<option value="${item.value}">${item.label}</option>`).join("")
        : `<option value="">请先创建订单</option>`;

    processSelect.innerHTML = processDefs.length
        ? processDefs.map((process) => `<option value="${process.id}">${process.name}</option>`).join("")
        : `<option value="">请先添加工艺类型</option>`;

    try {
        cachedMachines = await API.getMachines();
    } catch (error) {
        cachedMachines = [];
    }

    machineDiv.innerHTML = cachedMachines.length
        ? `<div class="checkbox-group">${cachedMachines.map((machine) => `
            <label><input type="checkbox" value="${machine.id}" class="route-machine-cb"> ${machine.name}</label>
        `).join("")}</div>`
        : `<span style="font-size:12px;color:var(--text-muted)">请先添加设备</span>`;
}

document.getElementById("btnAddRoute").addEventListener("click", async () => {
    const orderItemId = parseInt(document.getElementById("routeItem").value, 10);
    const processDefId = parseInt(document.getElementById("routeProcess").value, 10);
    const sequence = parseInt(document.getElementById("routeSeq").value, 10);
    const duration = parseFloat(document.getElementById("routeDuration").value);
    const setup = parseFloat(document.getElementById("routeSetup").value);

    if (!orderItemId || !processDefId) {
        showToast("请选择工单和工艺", "error");
        return;
    }

    const eligibleMachines = [];
    document.querySelectorAll(".route-machine-cb:checked").forEach((checkbox) => {
        eligibleMachines.push(parseInt(checkbox.value, 10));
    });

    if (!eligibleMachines.length) {
        showToast("请至少选择一台可用设备", "error");
        return;
    }

    try {
        await API.createProcessRoute({
            order_item_id: orderItemId,
            process_def_id: processDefId,
            sequence,
            eligible_machines: eligibleMachines,
            duration_per_unit: duration,
            setup_time: setup,
        });
        showToast("工艺路线已添加");
        renderRouteTableSummary(orderItemId, processDefId, sequence, duration, setup, eligibleMachines);
    } catch (error) {
        showToast("添加失败: " + error.message, "error");
    }
});

function renderRouteTablePlaceholder() {
    const tbody = document.getElementById("routeTableBody");
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--text-muted);padding:16px">已配置的工艺路线会在这里汇总显示</td></tr>`;
}

function renderRouteTableSummary(orderItemId, processDefId, sequence, duration, setup, eligibleMachines) {
    const tbody = document.getElementById("routeTableBody");
    const orderItem = cachedOrders.flatMap((order) => order.items).find((item) => item.id === orderItemId);
    const processDef = processDefs.find((item) => item.id === processDefId);
    const machineNames = cachedMachines
        .filter((machine) => eligibleMachines.includes(machine.id))
        .map((machine) => machine.name)
        .join("、");

    tbody.innerHTML = `
        <tr>
            <td>${orderItem ? orderItem.name : orderItemId}</td>
            <td>${processDef ? processDef.name : processDefId}</td>
            <td>${sequence}</td>
            <td>${duration} 分钟</td>
            <td>${setup} 分钟</td>
            <td>${machineNames || "-"}</td>
            <td>已添加</td>
        </tr>
    `;
}
