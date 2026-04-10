let allMachines = [];

async function loadMachines() {
    try {
        allMachines = await API.getMachines();
        renderMachineTable();
    } catch (error) {
        console.error(error);
        showToast("加载设备失败: " + error.message, "error");
    }
}

function renderMachineTable() {
    const tbody = document.getElementById("machineTableBody");
    if (!allMachines.length) {
        tbody.innerHTML = `<tr><td colspan="4" style="text-align:center;color:var(--text-muted);padding:30px">暂无设备数据</td></tr>`;
        return;
    }

    tbody.innerHTML = allMachines.map((machine) => `
        <tr>
            <td><strong>${machine.name}</strong></td>
            <td>${machine.machine_type}</td>
            <td>
                <select onchange="changeMachineStatus(${machine.id}, this.value)">
                    <option value="active" ${machine.status === "active" ? "selected" : ""}>运行中</option>
                    <option value="maintenance" ${machine.status === "maintenance" ? "selected" : ""}>维护中</option>
                </select>
            </td>
            <td>
                <button class="btn btn-text btn-sm" style="color:var(--danger)" onclick="deleteMachineById(${machine.id})">删除</button>
            </td>
        </tr>
    `).join("");
}

async function changeMachineStatus(id, status) {
    try {
        await API.updateMachine(id, { status });
        showToast("设备状态已更新");
        await loadMachines();
        await loadDashboard();
    } catch (error) {
        showToast("更新失败: " + error.message, "error");
    }
}

async function deleteMachineById(id) {
    if (!confirm("确定删除此设备吗？")) {
        return;
    }

    try {
        await API.deleteMachine(id);
        showToast("设备已删除");
        await loadMachines();
        await loadDashboard();
    } catch (error) {
        showToast("删除失败: " + error.message, "error");
    }
}

document.getElementById("btnNewMachine").addEventListener("click", async () => {
    const name = prompt("设备名称");
    if (!name) {
        return;
    }

    const type = prompt("设备类型，例如 CNC车床、铣床、磨床");
    if (!type) {
        return;
    }

    try {
        await API.createMachine({ name, machine_type: type, status: "active" });
        showToast("设备已添加");
        await loadMachines();
        await loadDashboard();
    } catch (error) {
        showToast("添加失败: " + error.message, "error");
    }
});
