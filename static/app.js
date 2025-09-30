let chartInstance = null;
let pieChartInstance = null;

document.getElementById('tempForm').onsubmit = async function(e) {
    e.preventDefault();
    const start = document.getElementById('start_date').value;
    const end = document.getElementById('end_date').value;
    const resultDiv = document.getElementById('result');
    resultDiv.innerText = "Loading...";
    try {
        const res = await fetch(`/average-temperature?start_date=${start}&end_date=${end}`);
        const data = await res.json();
        resultDiv.innerText =
            data.average_temperature !== undefined && data.average_temperature !== null
                ? `Average Temperature: ${data.average_temperature.toFixed(2)}`
                : (data.detail || 'No data');

        // Fetch chart data
        const chartRes = await fetch(`/chart-data?start_date=${start}&end_date=${end}`);
        const chartData = await chartRes.json();
        const labels = chartData.map(d => d["Date.Full"]);
        const temps = chartData.map(d => d["Data.Temperature.Avg Temp"]);

        // Render chart
        const ctx = document.getElementById('tempChart').getContext('2d');
        if (chartInstance) {
            chartInstance.destroy();
        }
        chartInstance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Day-wise Avg Temperature',
                    data: temps,
                    borderColor: '#1976d2',
                    backgroundColor: 'rgba(25, 118, 210, 0.1)',
                    fill: true,
                    tension: 0.2,
                    pointRadius: 3,
                    pointBackgroundColor: '#1976d2'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: true }
                },
                scales: {
                    x: {
                        title: { display: true, text: 'Date' }
                    },
                    y: {
                        title: { display: true, text: 'Avg Temp' }
                    }
                }
            }
        });
    } catch (err) {
        resultDiv.innerText = "Error fetching data.";
    }
};

document.getElementById('exportBtn').onclick = function() {
    const start = document.getElementById('start_date').value;
    const end = document.getElementById('end_date').value;
    if (!start || !end) {
        alert("Please select both start and end dates.");
        return;
    }
    const url = `/export?start_date=${start}&end_date=${end}`;
    window.open(url, '_blank');
};

document.getElementById('pieBtn').onclick = async function() {
    const start = document.getElementById('start_date').value;
    const end = document.getElementById('end_date').value;
    const threshold = document.getElementById('pie_temp').value;
    if (!threshold) {
        alert("Please enter a temperature threshold.");
        return;
    }
    let url = `/pie-data?temperature=${threshold}`;
    if (start && end) {
        url += `&start_date=${start}&end_date=${end}`;
    }
    try {
        const res = await fetch(url);
        const data = await res.json();
        const ctx = document.getElementById('pieChart').getContext('2d');
        if (pieChartInstance) {
            pieChartInstance.destroy();
        }
        pieChartInstance = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: [
                    `Above ${data.threshold}`,
                    `Below or Equal ${data.threshold}`
                ],
                datasets: [{
                    data: [data.above, data.below],
                    backgroundColor: ['#1976d2', '#90caf9']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: true }
                }
            }
        });
    } catch (err) {
        alert("Error fetching pie chart data.");
    }
};

document.getElementById('extremesBtn').onclick = async function() {
    const resultDiv = document.getElementById('extremesResult');
    resultDiv.innerText = "Loading...";
    try {
        const res = await fetch('/extremes');
        const data = await res.json();
        resultDiv.innerHTML = `
            <b>Hottest Day:</b> ${data.hottest_day.date} (${data.hottest_day.avg_temp.toFixed(2)}°)<br>
            <b>Coldest Day:</b> ${data.coldest_day.date} (${data.coldest_day.avg_temp.toFixed(2)}°)<br>
            <b>Hottest Month:</b> ${data.hottest_month.month} (${data.hottest_month.avg_temp.toFixed(2)}°)<br>
            <b>Coldest Month:</b> ${data.coldest_month.month} (${data.coldest_month.avg_temp.toFixed(2)}°)
        `;
    } catch (err) {
        resultDiv.innerText = "Error fetching extremes data.";
    }
};

document.getElementById('uploadForm').onsubmit = async function(e) {
    e.preventDefault();
    const fileInput = document.getElementById('csvFile');
    const resultDiv = document.getElementById('uploadResult');
    if (!fileInput.files.length) {
        resultDiv.innerText = "Please select a CSV file.";
        return;
    }
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    resultDiv.innerText = "Uploading...";
    try {
        const res = await fetch('/upload-csv', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        if (res.ok) {
            resultDiv.innerText = data.detail || "Upload successful.";
        } else {
            resultDiv.innerText = data.detail || "Upload failed.";
        }
    } catch (err) {
        resultDiv.innerText = "Error uploading file.";
    }
};

let tableData = [];
let currentPage = 1;
const pageSize = 10;

async function fetchTableData(startDate = '', endDate = '') {
    let url = '/page';
    if (startDate && endDate) {
        url += `?start_date=${startDate}&end_date=${endDate}`;
    }
    const res = await fetch(url);
    tableData = await res.json();
    currentPage = 1;
    renderTable();
}

function renderTable() {
    const tableHead = document.getElementById('dataTableHead');
    const tableBody = document.getElementById('dataTableBody');
    tableHead.innerHTML = '';
    tableBody.innerHTML = '';
    if (!tableData.length) {
        tableBody.innerHTML = '<tr><td colspan="100%">No data</td></tr>';
        document.getElementById('pagination').innerHTML = '';
        return;
    }
    const keys = Object.keys(tableData[0]);
    tableHead.innerHTML = '<tr>' + keys.map(k => `<th>${k}</th>`).join('') + '</tr>';
    const startIdx = (currentPage - 1) * pageSize;
    const endIdx = startIdx + pageSize;
    const pageRows = tableData.slice(startIdx, endIdx);
    tableBody.innerHTML = pageRows.map(row =>
        '<tr>' + keys.map(k => `<td>${row[k]}</td>`).join('') + '</tr>'
    ).join('');
    const totalPages = Math.ceil(tableData.length / pageSize);
    let pagHtml = '';
    if (totalPages > 1) {
        pagHtml += `<button data-page="1" ${currentPage === 1 ? 'disabled' : ''}>First</button>`;
        pagHtml += `<button data-page="${currentPage - 1}" ${currentPage === 1 ? 'disabled' : ''}>Prev</button>`;
        pagHtml += ` Page ${currentPage} of ${totalPages} `;
        pagHtml += `<button data-page="${currentPage + 1}" ${currentPage === totalPages ? 'disabled' : ''}>Next</button>`;
        pagHtml += `<button data-page="${totalPages}" ${currentPage === totalPages ? 'disabled' : ''}>Last</button>`;
    }
    document.getElementById('pagination').innerHTML = pagHtml;
}

document.getElementById('pagination').onclick = function(e) {
    if (e.target.tagName === 'BUTTON' && e.target.dataset.page) {
        const page = parseInt(e.target.dataset.page, 10);
        if (!isNaN(page)) {
            currentPage = page;
            renderTable();
        }
    }
};

document.getElementById('tableFilterForm').onsubmit = function(e) {
    e.preventDefault();
    const start = document.getElementById('table_start_date').value;
    const end = document.getElementById('table_end_date').value;
    fetchTableData(start, end);
};

window.addEventListener('DOMContentLoaded', () => {
    fetchTableData();
});
