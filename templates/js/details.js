let currentReport = null;
let isEditMode = false;

document.addEventListener('DOMContentLoaded', function() {
    loadStatuses();
    loadReport();
});

async function loadStatuses() {
    try {
        const response = await fetch('/api/statuses');
        const statuses = await response.json();
        
        const statusField = document.getElementById('statusField');
        const newStatusField = document.getElementById('newStatusField');
        
        statuses.forEach(status => {
            const option1 = document.createElement('option');
            option1.value = status;
            option1.textContent = status;
            statusField.appendChild(option1);
            
            const option2 = document.createElement('option');
            option2.value = status;
            option2.textContent = status;
            newStatusField.appendChild(option2);
        });
    } catch (error) {
        console.error('Error loading statuses:', error);
    }
}

async function loadReport() {
    try {
        const response = await fetch(`/api/reports/${reportId}`);
        currentReport = await response.json();
        
        document.getElementById('reportNumber').textContent = `#${currentReport.report_number}`;
        document.getElementById('statusField').value = currentReport.status;
        document.getElementById('dateField').value = currentReport.date;
        document.getElementById('timeField').value = currentReport.time;
        document.getElementById('carModelField').value = currentReport.car_model;
        document.getElementById('carColorField').value = currentReport.car_color;
        document.getElementById('cityField').value = currentReport.city;
        document.getElementById('ownerNameField').value = currentReport.owner_name;
        document.getElementById('ownerPhoneField').value = currentReport.owner_phone || '';
        document.getElementById('ownerIdField').value = currentReport.owner_id || '';
        document.getElementById('descriptionField').value = currentReport.description || '';
        document.getElementById('newStatusField').value = currentReport.status;
        
        renderUpdates(currentReport.updates);
    } catch (error) {
        console.error('Error loading report:', error);
        alert('حدث خطأ أثناء تحميل البلاغ');
    }
}

function renderUpdates(updates) {
    const container = document.getElementById('updatesList');
    container.innerHTML = '';
    
    if (!updates || updates.length === 0) {
        container.innerHTML = '<p class="text-gray-500 text-center">لا توجد تحديثات</p>';
        return;
    }
    
    updates.forEach(update => {
        const div = document.createElement('div');
        div.className = 'bg-gray-50 rounded-lg p-4';
        div.style.borderRight = '4px solid #00897B';
        div.innerHTML = `
            <div class="flex justify-between items-start mb-2">
                <span class="text-sm text-gray-500">${update.created_at}</span>
                <span class="text-xs text-gray-400">${update.updated_by}</span>
            </div>
            ${update.old_status && update.new_status && update.old_status !== update.new_status ? `
                <div class="flex items-center gap-2 mb-2">
                    <span class="px-2 py-1 rounded text-xs ${getStatusClass(update.old_status)}">${update.old_status}</span>
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4 text-gray-400" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M12.293 5.293a1 1 0 011.414 0l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-2.293-2.293a1 1 0 010-1.414z" clip-rule="evenodd" />
                    </svg>
                    <span class="px-2 py-1 rounded text-xs ${getStatusClass(update.new_status)}">${update.new_status}</span>
                </div>
            ` : ''}
            ${update.update_note ? `<p class="text-gray-600 text-sm">${update.update_note}</p>` : ''}
        `;
        container.appendChild(div);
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

function toggleEditMode() {
    isEditMode = !isEditMode;
    const fields = ['statusField', 'dateField', 'timeField', 'carModelField', 'carColorField', 
                   'cityField', 'ownerNameField', 'ownerPhoneField', 'ownerIdField', 'descriptionField'];
    
    fields.forEach(id => {
        document.getElementById(id).disabled = !isEditMode;
    });
    
    document.getElementById('editActions').classList.toggle('hidden', !isEditMode);
    document.getElementById('editBtn').textContent = isEditMode ? 'إلغاء التعديل' : 'تعديل البيانات';
    
    if (!isEditMode && currentReport) {
        document.getElementById('statusField').value = currentReport.status;
        document.getElementById('dateField').value = currentReport.date;
        document.getElementById('timeField').value = currentReport.time;
        document.getElementById('carModelField').value = currentReport.car_model;
        document.getElementById('carColorField').value = currentReport.car_color;
        document.getElementById('cityField').value = currentReport.city;
        document.getElementById('ownerNameField').value = currentReport.owner_name;
        document.getElementById('ownerPhoneField').value = currentReport.owner_phone || '';
        document.getElementById('ownerIdField').value = currentReport.owner_id || '';
        document.getElementById('descriptionField').value = currentReport.description || '';
    }
}

function cancelEdit() {
    toggleEditMode();
}

async function updateReport(event) {
    event.preventDefault();
    
    const data = {
        status: document.getElementById('statusField').value,
        date: document.getElementById('dateField').value,
        time: document.getElementById('timeField').value,
        car_model: document.getElementById('carModelField').value,
        car_color: document.getElementById('carColorField').value,
        city: document.getElementById('cityField').value,
        owner_name: document.getElementById('ownerNameField').value,
        owner_phone: document.getElementById('ownerPhoneField').value,
        owner_id: document.getElementById('ownerIdField').value,
        description: document.getElementById('descriptionField').value,
        update_note: 'تم تحديث بيانات البلاغ',
        updated_by: 'المستخدم'
    };
    
    try {
        const response = await fetch(`/api/reports/${reportId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            currentReport = await response.json();
            renderUpdates(currentReport.updates);
            toggleEditMode();
            alert('تم تحديث البلاغ بنجاح');
        } else {
            throw new Error('Failed to update report');
        }
    } catch (error) {
        console.error('Error updating report:', error);
        alert('حدث خطأ أثناء تحديث البلاغ');
    }
}

async function addUpdate(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    
    if (!data.update_note && data.new_status === currentReport.status) {
        alert('الرجاء إضافة ملاحظة أو تغيير الحالة');
        return;
    }
    
    try {
        const response = await fetch(`/api/reports/${reportId}/updates`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            form.reset();
            loadReport();
            alert('تم إضافة التحديث بنجاح');
        } else {
            throw new Error('Failed to add update');
        }
    } catch (error) {
        console.error('Error adding update:', error);
        alert('حدث خطأ أثناء إضافة التحديث');
    }
}
