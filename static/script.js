// ---- Upload Page ----
const dropZone   = document.getElementById('dropZone');
const fileInput  = document.getElementById('fileInput');
const fileInfo   = document.getElementById('fileInfo');
const analyseBtn = document.getElementById('analyseBtn');
const loadingBox = document.getElementById('loadingBox');
const errorBox   = document.getElementById('errorBox');

let selectedFile = null;

if (dropZone) {
  dropZone.addEventListener('click', () => fileInput.click());

  dropZone.addEventListener('dragover', e => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
  });
  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
  dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    handleFile(e.dataTransfer.files[0]);
  });

  fileInput.addEventListener('change', () => handleFile(fileInput.files[0]));

  analyseBtn.addEventListener('click', uploadAndAnalyse);
}

function handleFile(file) {
  if (!file || !file.name.endsWith('.csv')) {
    showError('Please select a valid CSV file.');
    return;
  }
  selectedFile = file;
  fileInfo.textContent = `Selected: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
  fileInfo.classList.remove('hidden');
  analyseBtn.disabled = false;
  errorBox.classList.add('hidden');
}

async function uploadAndAnalyse() {
  if (!selectedFile) return;
  loadingBox.classList.remove('hidden');
  analyseBtn.disabled = true;
  errorBox.classList.add('hidden');

  const formData = new FormData();
  formData.append('file', selectedFile);
document.getElementById("analyseBtn").addEventListener("click", () => {
  document.getElementById("loadingBox").classList.remove("hidden");
});
  try {
    const res  = await fetch('/upload', { method: 'POST', body: formData });
    const data = await res.json();
    if (!res.ok) { showError(data.error || 'Upload failed.'); return; }

    sessionStorage.setItem('results', JSON.stringify(data));
    window.location.href = '/results';
  } catch (err) {
    showError('Server error. Please try again.');
  } finally {
    loadingBox.classList.add('hidden');
    analyseBtn.disabled = false;
  }
}

function showError(msg) {
  if (errorBox) {
    errorBox.textContent = msg;
    errorBox.classList.remove('hidden');
  }
}

// ---- Results Page ----
const tableBody    = document.getElementById('tableBody');
const summaryCards = document.getElementById('summaryCards');

if (tableBody) {
  const data = JSON.parse(sessionStorage.getItem('results') || '{}');

  if (summaryCards) {
    summaryCards.innerHTML = `
      <div class="card"><div class="number">${data.total_messages || 0}</div><div class="label">Total messages</div></div>
      <div class="card"><div class="number">${data.suspicious_count || 0}</div><div class="label">Suspicious messages</div></div>
      <div class="card"><div class="number">${(data.suspicious_users || []).length}</div><div class="label">Flagged users</div></div>
    `;
  }

  (data.suspicious_users || []).forEach(user => {
    const level = user.risk_score >= 70 ? 'high' : user.risk_score >= 40 ? 'medium' : 'low';
    const kwHtml = (user.keywords || []).map(k => `<span>${k}</span>`).join('');
    tableBody.innerHTML += `
      <tr>
        <td><strong>${user.username}</strong></td>
        <td>${user.risk_score}</td>
        <td>${user.suspicious_count}</td>
        <td class="keywords">${kwHtml}</td>
        <td><span class="badge badge-${level}">${level.toUpperCase()}</span></td>
      </tr>`;
  });

  const recId = data.record_id;
  document.getElementById('csvBtn')?.addEventListener('click', () => {
    window.location.href = `/report/csv/${recId}`;
  });
  document.getElementById('pdfBtn')?.addEventListener('click', () => {
    window.location.href = `/report/pdf/${recId}`;
  });
}