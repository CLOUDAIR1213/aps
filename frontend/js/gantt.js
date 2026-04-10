let scheduleData = [];
let zoomLevel = 1;

async function loadScheduleResult() {
    try {
        const result = await API.getScheduleResult();
        scheduleData = result.operations || [];
        renderGanttChart();
    } catch (error) {
        console.error(error);
    }
}

function renderGanttChart() {
    const container = document.getElementById("ganttContainer");
    const info = document.getElementById("scheduleInfo");

    if (!scheduleData.length) {
        container.innerHTML = `<div style="padding:60px;text-align:center;color:var(--text-muted)">
            <p style="font-size:16px;margin-bottom:8px">暂无排产数据</p>
            <p style="font-size:13px">请先创建订单并配置工艺路线，然后点击“一键排产”</p>
        </div>`;
        info.innerHTML = "";
        return;
    }

    const makespan = Math.max(...scheduleData.map((operation) => operation.end_time));
    info.innerHTML = `
        排程编号: <strong>${scheduleData[0].schedule_run_id}</strong>
        &nbsp;|&nbsp; 总完工时间: <strong>${formatMinutes(makespan)}</strong>
        &nbsp;|&nbsp; 工序数: <strong>${scheduleData.length}</strong>
    `;

    const machines = [...new Set(scheduleData.map((operation) => operation.machine_id))].sort((a, b) => a - b);
    const machineMap = {};
    scheduleData.forEach((operation) => {
        machineMap[operation.machine_id] = operation.machine_name;
    });

    const colors = [
        "#0f766e", "#ef4444", "#22c55e", "#f59e0b", "#8b5cf6",
        "#ec4899", "#06b6d4", "#f97316", "#14b8a6", "#6366f1",
    ];
    const colorMap = {};
    let colorIndex = 0;
    [...scheduleData]
        .sort((a, b) => a.order_item_id - b.order_item_id)
        .forEach((operation) => {
            if (!colorMap[operation.order_item_id]) {
                colorMap[operation.order_item_id] = colors[colorIndex % colors.length];
                colorIndex += 1;
            }
        });

    const rowHeight = 48;
    const labelWidth = 148;
    const timeWidth = Math.max(10, 8 * zoomLevel);
    const headerHeight = 36;
    const svgHeight = headerHeight + machines.length * rowHeight + 20;
    const svgWidth = labelWidth + makespan * timeWidth + 20;

    let svgContent = `<svg width="${svgWidth}" height="${svgHeight}" xmlns="http://www.w3.org/2000/svg">`;
    svgContent += `<rect x="0" y="0" width="${svgWidth}" height="${svgHeight}" fill="white"/>`;
    svgContent += `<rect x="${labelWidth}" y="0" width="${svgWidth - labelWidth}" height="${headerHeight}" fill="#f8fafc"/>`;

    for (let time = 0; time <= makespan; time += 60) {
        const x = labelWidth + time * timeWidth;
        if (x > svgWidth) {
            break;
        }
        svgContent += `<line x1="${x}" y1="0" x2="${x}" y2="${headerHeight}" stroke="#e2e8f0" stroke-width="1"/>`;
        svgContent += `<text x="${x + 4}" y="22" class="gantt-time-label">${Math.floor(time / 60)}:00</text>`;
    }

    machines.forEach((machineId, row) => {
        const y = headerHeight + row * rowHeight;
        const machineName = machineMap[machineId] || `设备 #${machineId}`;

        svgContent += `<rect x="0" y="${y}" width="${labelWidth}" height="${rowHeight}" fill="${row % 2 === 0 ? "#fafbfc" : "#f1f5f9"}"/>`;
        svgContent += `<rect x="${labelWidth}" y="${y}" width="${svgWidth - labelWidth}" height="${rowHeight}" fill="${row % 2 === 0 ? "#fafbfc" : "#f1f5f9"}"/>`;
        svgContent += `<text x="12" y="${y + rowHeight / 2 + 4}" class="gantt-row-label">${machineName}</text>`;

        for (let time = 0; time <= makespan; time += 60) {
            const x = labelWidth + time * timeWidth;
            if (x > svgWidth) {
                break;
            }
            svgContent += `<line x1="${x}" y1="${y}" x2="${x}" y2="${y + rowHeight}" class="gantt-grid-line"/>`;
        }

        scheduleData
            .filter((operation) => operation.machine_id === machineId)
            .forEach((operation) => {
                const x = labelWidth + operation.start_time * timeWidth;
                const width = Math.max(4, (operation.end_time - operation.start_time) * timeWidth);
                const barY = y + 8;
                const barHeight = rowHeight - 16;
                const color = colorMap[operation.order_item_id] || "#0f766e";

                svgContent += `<rect class="gantt-bar"
                    x="${x}" y="${barY}" width="${width}" height="${barHeight}"
                    fill="${color}"
                    data-tip="${operation.order_item_name}|${operation.process_name}|${operation.customer}|${operation.start_time}|${operation.end_time}|${operation.sequence}"
                />`;

                if (width > 40) {
                    svgContent += `<text x="${x + 4}" y="${barY + barHeight / 2 + 4}" font-size="10" fill="white" pointer-events="none">${operation.order_item_name}</text>`;
                }
            });
    });

    svgContent += `</svg>`;
    container.innerHTML = svgContent;

    container.querySelectorAll(".gantt-bar").forEach((bar) => {
        bar.addEventListener("mouseenter", showTooltip);
        bar.addEventListener("mousemove", moveTooltip);
        bar.addEventListener("mouseleave", hideTooltip);
    });
}

function showTooltip(event) {
    const tip = document.getElementById("ganttTooltip");
    const data = event.target.dataset.tip.split("|");
    tip.innerHTML = `
        <strong>${data[0]}</strong><br>
        工艺: ${data[1]}<br>
        客户: ${data[2]}<br>
        开始: ${formatMinutes(parseFloat(data[3]))}<br>
        结束: ${formatMinutes(parseFloat(data[4]))}<br>
        耗时: ${formatMinutes(parseFloat(data[4]) - parseFloat(data[3]))}<br>
        工序序号: ${data[5]}
    `;
    tip.style.display = "block";
}

function moveTooltip(event) {
    const tip = document.getElementById("ganttTooltip");
    tip.style.left = `${event.clientX + 12}px`;
    tip.style.top = `${event.clientY - 10}px`;
}

function hideTooltip() {
    document.getElementById("ganttTooltip").style.display = "none";
}

document.getElementById("btnZoomIn").addEventListener("click", () => {
    zoomLevel = Math.min(5, zoomLevel + 0.5);
    document.getElementById("zoomLabel").textContent = `${zoomLevel}x`;
    renderGanttChart();
});

document.getElementById("btnZoomOut").addEventListener("click", () => {
    zoomLevel = Math.max(0.5, zoomLevel - 0.5);
    document.getElementById("zoomLabel").textContent = `${zoomLevel}x`;
    renderGanttChart();
});
