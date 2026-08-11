document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('analysis-form');
  const uploadZone = document.getElementById('upload-zone');
  const fileInput = document.getElementById('fabric-file');
  const previewImg = document.getElementById('preview-img');
  const fileInfo = document.getElementById('file-info');
  const imagePreview = document.getElementById('image-preview');
  
  const analyzeBtn = document.getElementById('analyze-btn');
  const spinner = document.getElementById('spinner');
  const resultsArea = document.getElementById('results-area');
  const alertArea = document.getElementById('alert-area');

  // Drag and drop handlers
  uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('dragover');
  });

  uploadZone.addEventListener('dragleave', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
  });

  uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      fileInput.files = e.dataTransfer.files;
      showPreview(fileInput.files[0]);
    }
  });

  uploadZone.addEventListener('click', () => {
    fileInput.click();
  });

  fileInput.addEventListener('change', () => {
    if (fileInput.files && fileInput.files.length > 0) {
      showPreview(fileInput.files[0]);
    }
  });

  function showPreview(file) {
    const reader = new FileReader();
    reader.onload = (e) => {
      previewImg.src = e.target.result;
      const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
      fileInfo.textContent = `${file.name} (${sizeMB} MB)`;
      imagePreview.style.display = 'block';
    };
    reader.readAsDataURL(file);
  }

  // Form submission
  if(form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      
      const formData = new FormData(form);
      
      analyzeBtn.disabled = true;
      spinner.classList.add('active');
      resultsArea.style.display = 'none';
      alertArea.innerHTML = '';
      
      try {
        const response = await fetch('/api/analyze', {
          method: 'POST',
          body: formData
        });
        
        const data = await response.json();
        
        if (data.error) {
          showAlert('error', data.error);
        } else if (data.success) {
          showAlert('success', '✅ Fabric analysis completed successfully!');
          renderResults(data.result);
        }
      } catch (err) {
        showAlert('error', `Request failed: ${err.message}`);
      } finally {
        analyzeBtn.disabled = false;
        spinner.classList.remove('active');
      }
    });
  }

  function showAlert(type, msg) {
    alertArea.innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
  }
});

function renderResults(result) {
  const resultsArea = document.getElementById('results-area');
  
  if (!result || typeof result !== 'object') {
    return;
  }
  
  document.getElementById('overview-block').textContent = result.overview || '';
  document.getElementById('metric-area').textContent = (result.estimated_usable_area_m2 || '—') + ' m²';
  document.getElementById('metric-confidence').textContent = result.confidence || '—';
  document.getElementById('metric-waste').textContent = result.waste_risk || '—';
  
  const panels = [
    { label: 'Fabric Type', key: 'fabric_type' },
    { label: 'Colors', key: 'colors' },
    { label: 'Pattern', key: 'pattern' },
    { label: 'Texture', key: 'texture' },
    { label: 'Best Garments', key: 'best_garments', isList: true },
    { label: 'Construction Notes', key: 'construction_notes' },
    { label: 'Care Notes', key: 'care_notes' }
  ];
  
  let html = '';
  for (const p of panels) {
    if (result[p.key]) {
      let val = result[p.key];
      if (p.isList && Array.isArray(val)) {
        val = val.join(', ');
      }
      html += `
        <div class="result-panel">
          <div class="result-panel-label">${p.label}</div>
          <div class="result-panel-value">${val}</div>
        </div>
      `;
    }
  }
  
  document.getElementById('detail-panels').innerHTML = html;
  resultsArea.style.display = 'block';
}
