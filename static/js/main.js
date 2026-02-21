// ─────────────────────────────────────────────
// FILE UPLOAD
// ─────────────────────────────────────────────
const uploadZone = document.getElementById('uploadZone');
const resumeFile = document.getElementById('resumeFile');
const uploadStatus = document.getElementById('uploadStatus');

['dragenter', 'dragover'].forEach(e => {
  uploadZone.addEventListener(e, ev => {
    ev.preventDefault();
    uploadZone.classList.add('drag-over');
  });
});

['dragleave', 'drop'].forEach(e => {
  uploadZone.addEventListener(e, ev => {
    ev.preventDefault();
    uploadZone.classList.remove('drag-over');
  });
});

uploadZone.addEventListener('drop', ev => {
  const file = ev.dataTransfer.files[0];
  if (file) handleFile(file);
});

resumeFile.addEventListener('change', () => {
  if (resumeFile.files[0]) handleFile(resumeFile.files[0]);
});

function handleFile(file) {
  uploadStatus.textContent = `✓ ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
}

// ─────────────────────────────────────────────
// TABS
// ─────────────────────────────────────────────
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.add('hidden'));
    tab.classList.add('active');
    document.getElementById('tab-' + tab.dataset.tab).classList.remove('hidden');
  });
});

// ─────────────────────────────────────────────
// MAIN ANALYSIS
// ─────────────────────────────────────────────
async function runAnalysis() {
  const resumeText = document.getElementById('resumeText').value;
  const jobDesc = document.getElementById('jobDescription').value;
  const resumeFileInput = document.getElementById('resumeFile');
  
  if (!jobDesc.trim()) {
    alert('Please paste the Job Description first.');
    return;
  }
  
  if (!resumeText.trim() && !resumeFileInput.files[0]) {
    alert('Please paste your resume text or upload a file.');
    return;
  }
  
  // Show loading state
  document.getElementById('analyzeBtn').querySelector('.btn-text').classList.add('hidden');
  document.getElementById('btnLoader').classList.remove('hidden');
  document.getElementById('analyzeBtn').querySelector('.btn-icon').classList.add('hidden');
  
  const formData = new FormData();
  if (resumeFileInput.files[0]) {
    formData.append('resume_file', resumeFileInput.files[0]);
  } else {
    formData.append('resume_text', resumeText);
  }
  formData.append('job_description', jobDesc);
  
  try {
    const response = await fetch('/analyze', {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    
    if (data.error) {
      alert('Error: ' + data.error);
      return;
    }
    
    renderResults(data);
    
  } catch (err) {
    alert('Something went wrong. Make sure the Flask server is running.');
    console.error(err);
  } finally {
    document.getElementById('analyzeBtn').querySelector('.btn-text').classList.remove('hidden');
    document.getElementById('btnLoader').classList.add('hidden');
    document.getElementById('analyzeBtn').querySelector('.btn-icon').classList.remove('hidden');
  }
}

// ─────────────────────────────────────────────
// RENDER RESULTS
// ─────────────────────────────────────────────
function renderResults(data) {
  // Show results panel
  document.getElementById('resultsPlaceholder').classList.add('hidden');
  document.getElementById('resultsContent').classList.remove('hidden');
  
  // Animate score ring
  const score = data.overall_score || 0;
  const circumference = 326.7;
  const offset = circumference - (score / 100) * circumference;
  
  setTimeout(() => {
    const ring = document.getElementById('scoreRingFill');
    ring.style.strokeDashoffset = offset;
    
    // Animate number
    animateNumber('overallScore', 0, score, 1500);
  }, 100);
  
  // Section scores
  setBar('atsBar', data.ats_score);
  setBar('skillBar', data.skill_match_score);
  setBar('expBar', data.section_scores?.experience || 0);
  setBar('eduBar', data.section_scores?.education || 0);
  
  setTimeout(() => {
    document.getElementById('atsScore').textContent = data.ats_score + '%';
    document.getElementById('skillScore').textContent = data.skill_match_score + '%';
    document.getElementById('expScore').textContent = (data.section_scores?.experience || 0) + '%';
    document.getElementById('eduScore').textContent = (data.section_scores?.education || 0) + '%';
  }, 600);
  
  // Render all tabs
  renderSkills(data);
  renderATS(data);
  renderCourses(data);
  renderSuggestions(data);
  renderRoles(data);
  
  // Scroll to results
  document.getElementById('resultsContent').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function setBar(id, val) {
  setTimeout(() => {
    document.getElementById(id).style.width = Math.min(100, val) + '%';
  }, 600);
}

function animateNumber(id, from, to, duration) {
  const el = document.getElementById(id);
  const start = performance.now();
  const update = (time) => {
    const progress = Math.min((time - start) / duration, 1);
    const ease = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.round(from + (to - from) * ease);
    if (progress < 1) requestAnimationFrame(update);
  };
  requestAnimationFrame(update);
}

// ─────────────────────────────────────────────
// SKILLS TAB
// ─────────────────────────────────────────────
function renderSkills(data) {
  document.getElementById('matchedCount').textContent = data.total_matched || 0;
  document.getElementById('missingCount').textContent = data.missing_skills?.length || 0;
  
  const grid = document.getElementById('skillsGrid');
  grid.innerHTML = '';
  
  const cats = data.skills_by_category || {};
  
  if (Object.keys(cats).length === 0) {
    grid.innerHTML = '<p style="color:var(--text3);font-size:13px;">No skill categories detected. Make sure your resume has a Skills section.</p>';
    return;
  }
  
  Object.entries(cats).forEach(([cat, info]) => {
    if (!info.required || info.required.length === 0) return;
    
    const div = document.createElement('div');
    div.className = 'skills-category';
    
    const chipsHtml = [
      ...info.you_have.map(s => `<span class="chip-lg matched">✓ ${s}</span>`),
      ...info.missing.map(s => `<span class="chip-lg missing">✗ ${s}</span>`)
    ].join('');
    
    div.innerHTML = `
      <div class="cat-title">${cat}</div>
      <div class="chips-row">${chipsHtml}</div>
    `;
    grid.appendChild(div);
  });
  
  // Fallback if no categories matched but skills exist
  if (grid.children.length === 0 && data.matched_skills?.length > 0) {
    const div = document.createElement('div');
    div.className = 'skills-category';
    div.innerHTML = `
      <div class="cat-title">Matched Skills</div>
      <div class="chips-row">
        ${data.matched_skills.map(s => `<span class="chip-lg matched">✓ ${s}</span>`).join('')}
        ${(data.missing_skills || []).map(s => `<span class="chip-lg missing">✗ ${s}</span>`).join('')}
      </div>
    `;
    grid.appendChild(div);
  }
}

// ─────────────────────────────────────────────
// ATS TAB
// ─────────────────────────────────────────────
function renderATS(data) {
  document.getElementById('atsScoreDisplay').textContent = data.ats_score + '%';
  
  const badge = document.getElementById('atsBadge');
  const score = data.ats_score;
  if (score >= 70) badge.style.borderColor = 'var(--green)';
  else if (score >= 50) badge.style.borderColor = 'var(--yellow)';
  else badge.style.borderColor = 'var(--red)';
  
  const list = document.getElementById('atsChecklist');
  list.innerHTML = (data.ats_checks || []).map(item => `
    <div class="ats-check-item">
      <div class="check-icon ${item.status}">
        ${item.status === 'pass' ? '✓' : item.status === 'warn' ? '!' : '✗'}
      </div>
      <span class="check-text">${item.check}</span>
    </div>
  `).join('');
}

// ─────────────────────────────────────────────
// COURSES TAB
// ─────────────────────────────────────────────
function renderCourses(data) {
  const list = document.getElementById('coursesList');
  const courses = data.course_recommendations || [];
  
  if (courses.length === 0) {
    list.innerHTML = '<p style="color:var(--accent3);font-size:14px;">🎉 Great! No major skill gaps detected. Your resume matches the job description well.</p>';
    return;
  }
  
  list.innerHTML = courses.map(c => `
    <div class="course-card">
      <span class="course-skill">${c.skill}</span>
      <div class="course-info">
        <div class="course-name">${c.course}</div>
        <div class="course-platform">${c.platform}</div>
      </div>
      <a href="${c.url}" target="_blank" class="course-link">View →</a>
    </div>
  `).join('');
}

// ─────────────────────────────────────────────
// SUGGESTIONS TAB
// ─────────────────────────────────────────────
function renderSuggestions(data) {
  const list = document.getElementById('suggestionsList');
  const suggestions = data.suggestions || [];
  
  list.innerHTML = suggestions.map(s => `
    <div class="suggestion-card ${s.priority}">
      <div class="suggestion-priority">${s.priority} priority</div>
      <div class="suggestion-message">${s.message}</div>
      <div class="suggestion-detail">${s.detail}</div>
    </div>
  `).join('');
}

// ─────────────────────────────────────────────
// ROLES TAB
// ─────────────────────────────────────────────
function renderRoles(data) {
  const list = document.getElementById('rolesList');
  const roles = data.role_predictions || [];
  
  if (roles.length === 0) {
    list.innerHTML = '<p style="color:var(--text3);font-size:13px;">Not enough skills detected to predict roles. Add more skills to your resume.</p>';
    return;
  }
  
  list.innerHTML = roles.map(r => `
    <div class="role-card">
      <div style="flex:1">
        <div style="display:flex;align-items:center;gap:16px;margin-bottom:8px">
          <div class="role-name">${r.role}</div>
          <div class="role-bar-wrap">
            <div class="role-bar" style="width:${r.match}%"></div>
          </div>
          <div class="role-pct-badge">${r.match}%</div>
        </div>
        <div class="chips-row">
          ${r.matched_skills.map(s => `<span class="chip matched">${s}</span>`).join('')}
        </div>
      </div>
    </div>
  `).join('');
}

// ─────────────────────────────────────────────
// SVG GRADIENT INJECTION
// ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const svg = document.querySelector('.score-ring');
  if (svg) {
    const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
    defs.innerHTML = `
      <linearGradient id="ringGradient" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#00d4ff"/>
        <stop offset="100%" stop-color="#a855f7"/>
      </linearGradient>
    `;
    svg.prepend(defs);
  }
});
