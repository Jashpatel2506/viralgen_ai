/**
 * ViralGen AI — Frontend Controller
 * Handles job submission, async polling, result rendering, history
 */

const ViralGen = (() => {

  // ── State ──────────────────────────────────────────────────
  let state = {
    selectedPersona: 'professional',
    selectedPlatform: 'instagram',
    currentJobId: null,
    pollingInterval: null,
    pollingCount: 0,
  };

  const POLL_INTERVAL_MS = 2500;
  const MAX_POLLS        = 80; // 3+ min timeout

  // ── DOM refs ──────────────────────────────────────────────
  const $ = id => document.getElementById(id);
  const el = {
    brief:        () => $('brief-input'),
    charCount:    () => $('char-count'),
    generateBtn:  () => $('generate-btn'),
    statusBar:    () => $('job-status-bar'),
    jobIdTag:     () => $('job-id-display'),
    progressFill: () => $('progress-fill'),
    statusBadge:  () => $('status-badge'),
    statusText:   () => $('status-text'),
    outputSection:() => $('output-section'),
    enhancedPrompt:() => $('enhanced-prompt-text'),
    historyTable: () => $('history-tbody'),
    historyEmpty: () => $('history-empty'),
  };

  // ── Init ──────────────────────────────────────────────────
  function init() {
    setupPersonaPills();
    setupPlatformTabs();
    setupBriefCounter();
    setupGenerateBtn();
    loadHistory();
    renderEmptyOutput();
  }

  // ── Persona pills ─────────────────────────────────────────
  function setupPersonaPills() {
    document.querySelectorAll('.persona-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        document.querySelectorAll('.persona-pill').forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        state.selectedPersona = pill.dataset.persona;
      });
    });
    document.querySelector(`[data-persona="${state.selectedPersona}"]`)?.classList.add('active');
  }

  // ── Platform tabs ─────────────────────────────────────────
  function setupPlatformTabs() {
    document.querySelectorAll('.platform-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        document.querySelectorAll('.platform-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        state.selectedPlatform = tab.dataset.platform;
      });
    });
    document.querySelector(`[data-platform="${state.selectedPlatform}"]`)?.classList.add('active');
  }

  // ── Brief counter ─────────────────────────────────────────
  function setupBriefCounter() {
    const inp = el.brief();
    if (!inp) return;
    inp.addEventListener('input', () => {
      const len = inp.value.length;
      const counter = el.charCount();
      if (counter) {
        counter.textContent = `${len}/500`;
        counter.parentElement.classList.toggle('warning', len > 450);
      }
    });
  }

  // ── Generate button ───────────────────────────────────────
  function setupGenerateBtn() {
    const btn = el.generateBtn();
    if (!btn) return;
    btn.addEventListener('click', handleGenerate);
  }

  async function handleGenerate() {
    const brief = el.brief()?.value.trim();
    if (!brief) { showToast('Please enter a brief', 'error'); return; }
    if (brief.length > 500) { showToast('Brief too long (max 500 chars)', 'error'); return; }

    stopPolling();
    setGenerating(true);
    showStatusBar('pending', '');
    renderEmptyOutput();

    try {
      const res = await fetch('/api/jobs/submit/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrf(),
        },
        body: JSON.stringify({
          brief,
          platform: state.selectedPlatform,
          persona: state.selectedPersona,
        }),
      });

      const data = await res.json();
      if (!res.ok) { throw new Error(data.error || 'Submission failed'); }

      state.currentJobId = data.job_id;
      el.jobIdTag().textContent = `JOB: ${data.job_id.substring(0, 8).toUpperCase()}`;
      showToast(`Job queued! ID: ${data.job_id.substring(0, 8)}`, 'info');
      startPolling(data.job_id);

    } catch (e) {
      showToast(e.message, 'error');
      setGenerating(false);
      hideStatusBar();
    }
  }

  // ── Polling ───────────────────────────────────────────────
  function startPolling(jobId) {
    state.pollingCount = 0;
    state.pollingInterval = setInterval(() => pollJob(jobId), POLL_INTERVAL_MS);
    pollJob(jobId); // immediate first poll
  }

  function stopPolling() {
    if (state.pollingInterval) {
      clearInterval(state.pollingInterval);
      state.pollingInterval = null;
    }
  }

  async function pollJob(jobId) {
    state.pollingCount++;
    if (state.pollingCount > MAX_POLLS) {
      stopPolling();
      showToast('Job timed out. Please try again.', 'error');
      setGenerating(false);
      return;
    }

    try {
      const res = await fetch(`/api/jobs/${jobId}/status/`);
      const data = await res.json();

      updateStatusBar(data.status, jobId);

      if (data.status === 'completed') {
        stopPolling();
        setGenerating(false);
        renderResult(data);
        loadHistory();
        showToast('Content generated! ✨', 'success');
      } else if (data.status === 'failed') {
        stopPolling();
        setGenerating(false);
        showToast(`Generation failed: ${data.error || 'Unknown error'}`, 'error');
        updateStatusBar('failed', jobId);
      }
    } catch (e) {
      console.warn('Polling error:', e);
    }
  }

  // ── Status bar ────────────────────────────────────────────
  function showStatusBar(status, jobId) {
    const bar = el.statusBar();
    if (!bar) return;
    bar.classList.add('visible');
    updateStatusBar(status, jobId);
  }

  function hideStatusBar() {
    el.statusBar()?.classList.remove('visible');
  }

  function updateStatusBar(status, jobId) {
    const badge = el.statusBadge();
    const fill  = el.progressFill();
    const txt   = el.statusText();

    if (badge) {
      badge.className = `status-badge ${status}`;
      badge.textContent = status;
    }

    const progress = { pending: 10, processing: 60, completed: 100, failed: 100 };
    if (fill) fill.style.width = `${progress[status] || 10}%`;

    const messages = {
      pending:    '⏳ Queued in worker pool',
      processing: '🤖 AI agents at work…',
      completed:  '✅ Generation complete',
      failed:     '❌ Generation failed',
    };
    if (txt) txt.textContent = messages[status] || status;
  }

  // ── Render result ─────────────────────────────────────────
  function renderEmptyOutput() {
    const section = el.outputSection();
    if (!section) return;
    section.innerHTML = `
      <div class="empty-state fade-in">
        <div class="empty-icon">🚀</div>
        <p>Enter a brief and hit Generate<br>to create your first campaign asset.</p>
      </div>`;
  }

  function renderResult(data) {
    const section = el.outputSection();
    if (!section) return;

    const copy = data.copy || {};
    const imageUrl = data.image_url;
    const platform = data.platform;
    const persona  = data.persona;

    section.innerHTML = `
      <div class="result-grid fade-in">

        <!-- Image -->
        <div class="result-image-card">
          ${imageUrl
            ? `<img src="${imageUrl}" alt="Generated visual" loading="lazy" />`
            : `<div class="image-placeholder">
                <span style="font-size:40px">🖼️</span>
                <span>No image generated</span>
               </div>`
          }
          <div class="image-meta">
            <span>${platform} · ${persona}</span>
            ${data.image_provider ? `<span class="provider-badge">${data.image_provider}</span>` : ''}
            ${imageUrl ? `<a href="${imageUrl}" download style="color:var(--accent-cyan);font-size:11px;font-family:var(--font-mono)">↓ Download</a>` : ''}
          </div>
        </div>

        <!-- Copy -->
        <div class="copy-output-card">
          <div class="copy-output-header">
            <h3>📝 Generated Copy</h3>
            <button class="btn-copy" onclick="ViralGen.copyAllCopy()">
              <span>📋</span> Copy All
            </button>
          </div>
          <div class="copy-body" id="copy-content">
            ${renderCopyFields(copy, platform)}
          </div>
        </div>
      </div>

      <!-- Enhanced Prompt -->
      ${data.enhanced_prompt ? `
      <div class="prompt-reveal fade-in">
        <div class="prompt-reveal-header">
          <span>⚡</span> Prompt Enhancer Agent Output
        </div>
        <div class="prompt-reveal-body" id="enhanced-prompt-text">${escapeHtml(data.enhanced_prompt)}</div>
      </div>` : ''}

      <!-- Metadata -->
      <div class="vg-card fade-in" style="padding:16px 24px;">
        <div style="display:flex;gap:24px;flex-wrap:wrap;font-family:var(--font-mono);font-size:12px;color:var(--text-muted);">
          <span>🆔 ${data.job_id?.substring(0,8).toUpperCase()}</span>
          <span>⏱ ${data.duration_seconds ? data.duration_seconds.toFixed(1) + 's' : 'N/A'}</span>
          <span>📱 ${capitalize(data.platform)}</span>
          <span>🎭 ${capitalize(data.persona)}</span>
        </div>
      </div>
    `;
  }

  function renderCopyFields(copy, platform) {
    if (!copy || Object.keys(copy).length === 0) {
      return '<p style="color:var(--text-dim);font-family:var(--font-mono);font-size:13px;">No copy generated.</p>';
    }

    let html = '';
    const fieldOrder = ['hook', 'caption', 'tweet', 'post', 'body', 'cta', 'hashtags', 'raw_copy'];

    // Render in preferred order
    fieldOrder.forEach(key => {
      if (!copy[key]) return;
      if (key === 'hashtags') {
        html += `<div class="copy-field">
          <div class="copy-field-label">Hashtags</div>
          <div class="hashtag-list">
            ${(Array.isArray(copy[key]) ? copy[key] : [copy[key]]).map(h => `<span class="hashtag">${escapeHtml(h)}</span>`).join('')}
          </div>
        </div>`;
      } else if (key !== 'persona' && key !== 'platform') {
        html += `<div class="copy-field">
          <div class="copy-field-label">${key.replace(/_/g,' ')}</div>
          <div class="copy-field-value">${escapeHtml(copy[key])}</div>
        </div>`;
      }
    });

    // Catch any extra keys
    Object.keys(copy).forEach(key => {
      if (!fieldOrder.includes(key) && key !== 'persona' && key !== 'platform') {
        html += `<div class="copy-field">
          <div class="copy-field-label">${key}</div>
          <div class="copy-field-value">${escapeHtml(String(copy[key]))}</div>
        </div>`;
      }
    });

    return html || '<p style="color:var(--text-dim);font-size:13px;">Copy data unavailable.</p>';
  }

  function copyAllCopy() {
    const content = document.getElementById('copy-content');
    if (!content) return;
    const text = content.innerText;
    navigator.clipboard.writeText(text)
      .then(() => showToast('Copy content copied! 📋', 'success'))
      .catch(() => showToast('Copy failed', 'error'));
  }

  // ── History ───────────────────────────────────────────────
  async function loadHistory() {
    try {
      const res = await fetch('/api/jobs/history/?per_page=15');
      const data = await res.json();
      renderHistory(data.jobs || []);
    } catch (e) {
      console.warn('History load error:', e);
    }
  }

  function renderHistory(jobs) {
    const tbody = el.historyTable();
    const empty = el.historyEmpty();
    if (!tbody) return;

    if (!jobs || jobs.length === 0) {
      tbody.innerHTML = '';
      if (empty) empty.style.display = 'block';
      return;
    }
    if (empty) empty.style.display = 'none';

    tbody.innerHTML = jobs.map(job => `
      <tr>
        <td><span style="font-family:var(--font-mono);font-size:11px;color:var(--accent-cyan)">${job.job_id?.substring(0,8).toUpperCase()}</span></td>
        <td><div class="brief-cell" title="${escapeHtml(job.brief)}">${escapeHtml(job.brief)}</div></td>
        <td><span style="font-size:12px">${platformEmoji(job.platform)} ${capitalize(job.platform)}</span></td>
        <td><span style="font-size:12px">${personaEmoji(job.persona)} ${capitalize(job.persona)}</span></td>
        <td><span class="status-badge ${job.status}">${job.status}</span></td>
        <td style="font-family:var(--font-mono);font-size:11px;color:var(--text-dim)">${formatTime(job.created_at)}</td>
        <td>${job.status === 'completed' ? `<button class="load-job-btn" onclick="ViralGen.loadJobResult('${job.job_id}')">View</button>` : '—'}</td>
      </tr>`).join('');
  }

  async function loadJobResult(jobId) {
    try {
      const res = await fetch(`/api/jobs/${jobId}/status/`);
      const data = await res.json();
      renderResult(data);
      updateStatusBar(data.status, jobId);
      el.statusBar()?.classList.add('visible');
      el.jobIdTag().textContent = `JOB: ${jobId.substring(0, 8).toUpperCase()}`;
      document.querySelector('.vg-grid')?.scrollIntoView({ behavior: 'smooth' });
    } catch (e) {
      showToast('Could not load job', 'error');
    }
  }

  // ── Helpers ───────────────────────────────────────────────
  function setGenerating(on) {
    const btn = el.generateBtn();
    if (!btn) return;
    btn.disabled = on;
    btn.classList.toggle('loading', on);
  }

  function getCsrf() {
    return document.cookie.split(';')
      .find(c => c.trim().startsWith('csrftoken='))
      ?.split('=')[1] || '';
  }

  function showToast(msg, type = 'info') {
    const container = document.querySelector('.toast-container') || (() => {
      const c = document.createElement('div');
      c.className = 'toast-container';
      document.body.appendChild(c);
      return c;
    })();

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = msg;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
  }

  function escapeHtml(str) {
    if (!str) return '';
    return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }

  function capitalize(s) { return s ? s[0].toUpperCase() + s.slice(1) : ''; }

  function platformEmoji(p) {
    return { instagram: '📸', linkedin: '💼', twitter: '🐦', facebook: '👥' }[p] || '📱';
  }

  function personaEmoji(p) {
    return { professional: '💼', witty: '😄', urgent: '⚡', inspirational: '✨', luxury: '👑' }[p] || '🎭';
  }

  function formatTime(iso) {
    if (!iso) return '—';
    try {
      return new Date(iso).toLocaleString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    } catch { return iso; }
  }

  // ── Public API ────────────────────────────────────────────
  return { init, loadJobResult, copyAllCopy };

})();

document.addEventListener('DOMContentLoaded', () => ViralGen.init());
