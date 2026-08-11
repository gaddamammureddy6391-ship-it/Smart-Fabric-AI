document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('design-form');
  const generateBtn = document.getElementById('generate-btn');
  const spinner = document.getElementById('spinner');
  const resultsArea = document.getElementById('results-area');
  const alertArea = document.getElementById('alert-area');
  const designSummary = document.getElementById('design-summary');
  const specPanels = document.getElementById('spec-panels');
  const imageContainer = document.getElementById('image-container');
  const generatedImage = document.getElementById('generated-image');
  const imageCaption = document.getElementById('image-caption');

  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      
      const formData = new FormData(form);
      
      generateBtn.disabled = true;
      spinner.classList.add('active');
      resultsArea.style.display = 'none';
      alertArea.innerHTML = '';
      
      try {
        const response = await fetch('/api/generate-design', {
          method: 'POST',
          body: formData
        });
        
        const data = await response.json();
        
        if (data.error) {
          showAlert('error', data.error);
        } else if (data.success) {
          showAlert('success', '🎉 Design generated successfully!');
          renderDesign(data);
        }
      } catch (err) {
        showAlert('error', `Generation failed: ${err.message}`);
      } finally {
        generateBtn.disabled = false;
        spinner.classList.remove('active');
      }
    });
  }

  function showAlert(type, msg) {
    alertArea.innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
  }

  function renderDesign(data) {
    const spec = data.design_spec;
    
    if (spec.design_summary) {
      designSummary.textContent = spec.design_summary;
    }
    
    const sections = [
      { label: 'Garment Details', key: 'garment_details' },
      { label: 'Fabric Usage', key: 'fabric_usage' },
      { label: 'Construction Details', key: 'construction_details' },
      { label: 'Styling', key: 'styling' }
    ];
    
    let html = '';
    for (const s of sections) {
      if (spec[s.key]) {
        let val = spec[s.key];
        if (Array.isArray(val)) {
          val = val.join('\n');
        } else if (typeof val !== 'string') {
          val = String(val);
        }
        const text = val.replace(/\n/g, '<br>');
        html += `
          <div class="result-panel">
            <div class="result-panel-label">${s.label}</div>
            <div class="result-panel-value">${text}</div>
          </div>
        `;
      }
    }
    specPanels.innerHTML = html;
    
    if (data.image_url) {
      generatedImage.src = data.image_url;
      imageCaption.textContent = data.description || '';
      imageContainer.style.display = 'block';
    } else {
      imageContainer.style.display = 'none';
    }
    
    resultsArea.style.display = 'block';
  }
});
