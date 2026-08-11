document.addEventListener('DOMContentLoaded', () => {
  const generateBtn = document.getElementById('generate-btn');
  const spinner = document.getElementById('spinner');
  const resultsArea = document.getElementById('results-area');
  const alertArea = document.getElementById('alert-area');
  const garmentsList = document.getElementById('garments-list');
  const tipsArea = document.getElementById('tips-area');
  const tipsList = document.getElementById('tips-list');

  if (generateBtn) {
    generateBtn.addEventListener('click', async () => {
      
      generateBtn.disabled = true;
      spinner.classList.add('active');
      resultsArea.style.display = 'none';
      alertArea.innerHTML = '';
      
      try {
        const response = await fetch('/api/recommendations', {
          method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.error) {
          showAlert('error', data.error);
        } else if (data.success) {
          showAlert('success', '✅ Recommendations generated successfully!');
          renderRecommendations(data.result);
        }
      } catch (err) {
        showAlert('error', `Recommendation failed: ${err.message}`);
      } finally {
        generateBtn.disabled = false;
        spinner.classList.remove('active');
      }
    });
  }

  function showAlert(type, msg) {
    alertArea.innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
  }

  function renderRecommendations(result) {
    if (!result || typeof result !== 'object') return;
    
    // Garments
    if (result.garments && result.garments.length > 0) {
      let html = '';
      result.garments.forEach((g, idx) => {
        html += `
          <div class="garment-card">
            <div class="garment-name">⭐ ${idx + 1}. ${g.name || 'Garment'}</div>
            <div class="garment-reason">${g.reason || ''}</div>
            <div class="garment-meta">
              <div class="garment-meta-item">
                <div class="garment-meta-label">Fabric Required</div>
                <div class="garment-meta-value">${g.fabric_required_m || '—'} m</div>
              </div>
              <div class="garment-meta-item">
                <div class="garment-meta-label">Difficulty</div>
                <div class="garment-meta-value">${g.difficulty || '—'}</div>
              </div>
              <div class="garment-meta-item">
                <div class="garment-meta-label">Waste Risk</div>
                <div class="garment-meta-value">${g.waste_risk || '—'}</div>
              </div>
            </div>
          </div>
        `;
      });
      garmentsList.innerHTML = html;
    } else {
      garmentsList.innerHTML = '<div class="alert alert-info">No garment recommendations available.</div>';
    }
    
    // Tips
    if (result.saving_tips && result.saving_tips.length > 0) {
      let tipsHtml = '';
      result.saving_tips.forEach(t => {
        tipsHtml += `<div class="tip-item"><span class="tip-dot">•</span> ${t}</div>`;
      });
      tipsList.innerHTML = tipsHtml;
      tipsArea.style.display = 'block';
    } else {
      tipsArea.style.display = 'none';
    }
    
    resultsArea.style.display = 'block';
  }
});
