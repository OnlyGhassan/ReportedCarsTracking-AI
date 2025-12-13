let dataTable;

document.addEventListener('DOMContentLoaded', function() {
    initializeFilters();
    loadReports();
    setDefaultDate();
});

function setDefaultDate() {
    const dateInput = document.querySelector('input[name="date"]');
    const timeInput = document.querySelector('input[name="time"]');
    if (dateInput) {
        dateInput.value = new Date().toISOString().split('T')[0];
    }
    if (timeInput) {
        const now = new Date();
        timeInput.value = now.toTimeString().slice(0, 5);
    }
}

async function initializeFilters() {
    const currentYear = new Date().getFullYear();
    const yearSelect = document.getElementById('filterYear');
    for (let year = currentYear; year >= currentYear - 5; year--) {
        const option = document.createElement('option');
        option.value = year;
        option.textContent = year;
        yearSelect.appendChild(option);
    }

    try {
        const citiesResponse = await fetch('/api/cities');
        const cities = await citiesResponse.json();
        const citySelect = document.getElementById('filterCity');
        cities.forEach(city => {
            const option = document.createElement('option');
            option.value = city;
            option.textContent = city;
            citySelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading cities:', error);
    }

    try {
        const statusesResponse = await fetch('/api/statuses');
        const statuses = await statusesResponse.json();
        const statusSelect = document.getElementById('filterStatus');
        statuses.forEach(status => {
            const option = document.createElement('option');
            option.value = status;
            option.textContent = status;
            statusSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading statuses:', error);
    }
}

async function loadReports(filters = {}) {
    try {
        const params = new URLSearchParams();
        if (filters.month) params.append('month', filters.month);
        if (filters.year) params.append('year', filters.year);
        if (filters.city) params.append('city', filters.city);
        if (filters.status) params.append('status', filters.status);
        if (filters.report_number) params.append('report_number', filters.report_number);

        const response = await fetch(`/api/reports?${params.toString()}`);
        const reports = await response.json();
        
        renderReports(reports);
    } catch (error) {
        console.error('Error loading reports:', error);
    }
}

function renderReports(reports) {
    if (dataTable) {
        dataTable.destroy();
    }

    const tbody = document.getElementById('reportsBody');
    tbody.innerHTML = '';

    reports.forEach(report => {
        const tr = document.createElement('tr');
        tr.className = 'border-b border-gray-200 hover:bg-gray-50 text-gray-700';
        tr.innerHTML = `
            <td class="px-4 py-3 font-mono" style="color: #00897B;">${report.report_number}</td>
            <td class="px-4 py-3"><span class="px-2 py-1 rounded-full text-xs font-medium ${getStatusClass(report.status)}">${report.status}</span></td>
            <td class="px-4 py-3">${report.date}</td>
            <td class="px-4 py-3">${report.time}</td>
            <td class="px-4 py-3">${report.car_model}</td>
            <td class="px-4 py-3">${report.car_color}</td>
            <td class="px-4 py-3">${report.city}</td>
            <td class="px-4 py-3">${report.owner_name}</td>
            <td class="px-4 py-3">
                <a href="/report/${report.id}" class="transition" style="color: #00897B;">
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 inline" viewBox="0 0 20 20" fill="currentColor">
                        <path d="M10 12a2 2 0 100-4 2 2 0 000 4z" />
                        <path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z" clip-rule="evenodd" />
                    </svg>
                    عرض
                </a>
            </td>
        `;
        tbody.appendChild(tr);
    });

    dataTable = $('#reportsTable').DataTable({
        language: {
            url: 'https://cdn.datatables.net/plug-ins/1.13.7/i18n/ar.json'
        },
        order: [[2, 'desc']],
        pageLength: 25,
        responsive: true
    });
}

function getStatusClass(status) {
    const classes = {
        'جديد': 'status-new',
        'قيد المراجعة': 'status-review',
        'قيد التحقيق': 'status-investigate',
        'تم الحل': 'status-resolved',
        'مغلق': 'status-closed',
        'ملغى': 'status-cancelled'
    };
    return classes[status] || 'status-new';
}

function applyFilters() {
    const filters = {
        report_number: document.getElementById('filterReportNumber').value,
        month: document.getElementById('filterMonth').value,
        year: document.getElementById('filterYear').value,
        city: document.getElementById('filterCity').value,
        status: document.getElementById('filterStatus').value
    };
    loadReports(filters);
}

function resetFilters() {
    document.getElementById('filterReportNumber').value = '';
    document.getElementById('filterMonth').value = '';
    document.getElementById('filterYear').value = '';
    document.getElementById('filterCity').value = '';
    document.getElementById('filterStatus').value = '';
    loadReports();
}

function openModal() {
    document.getElementById('modal').classList.remove('hidden');
    setDefaultDate();
}

function closeModal() {
    document.getElementById('modal').classList.add('hidden');
    document.getElementById('reportForm').reset();
}

async function submitReport(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());

    try {
        const response = await fetch('/api/reports', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            closeModal();
            loadReports();
            alert('تم إضافة البلاغ بنجاح');
        } else {
            throw new Error('Failed to create report');
        }
    } catch (error) {
        console.error('Error creating report:', error);
        alert('حدث خطأ أثناء إضافة البلاغ');
    }
}

document.getElementById('modal').addEventListener('click', function(e) {
    if (e.target === this) {
        closeModal();
    }
});
