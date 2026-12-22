/**
 * Main Interactive Application Script
 * Orchestrates all 52 PDF Tools, file dropzone, options panels, canvas signer,
 * and high-volume 500-1000 page translation progress tracker.
 */

let selectedTool = null;
let currentFiles = [];
let translationPollTimer = null;
let signatureCanvas = null;
let signatureCtx = null;
let isDrawing = false;

document.addEventListener("DOMContentLoaded", () => {
  initCategoryFilters();
  initSearch();
  initTheme();
  initLanguageDropdown();
  initModal();
  initDropzone();
  initSignaturePad();
});

// Toggle navigation dropdown (Convert PDF / All PDF Tools)
function toggleNavDropdown(event, dropdownId) {
  if (event) {
    event.preventDefault();
    event.stopPropagation();
  }
  const el = document.getElementById(dropdownId);
  const wasActive = el ? el.classList.contains("active") : false;
  document.querySelectorAll(".nav-item-dropdown").forEach(item => {
    item.classList.remove("active");
    const trig = item.querySelector(".nav-dropdown-trigger");
    if (trig) trig.setAttribute("aria-expanded", "false");
  });
  if (el && !wasActive) {
    el.classList.add("active");
    const trig = el.querySelector(".nav-dropdown-trigger");
    if (trig) trig.setAttribute("aria-expanded", "true");
  }
}

// Close dropdowns on outside click or escape
document.addEventListener("click", (e) => {
  if (!e.target.closest(".nav-item-dropdown")) {
    document.querySelectorAll(".nav-item-dropdown").forEach(item => {
      item.classList.remove("active");
      const trig = item.querySelector(".nav-dropdown-trigger");
      if (trig) trig.setAttribute("aria-expanded", "false");
    });
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    document.querySelectorAll(".nav-item-dropdown").forEach(item => {
      item.classList.remove("active");
      const trig = item.querySelector(".nav-dropdown-trigger");
      if (trig) trig.setAttribute("aria-expanded", "false");
    });
    closeMobileDrawer();
  }
});

// Full-screen Categorized Mobile Navigation Drawer
function toggleMobileDrawer(forceState) {
  const drawer = document.getElementById("mobile-nav-drawer");
  if (!drawer) return;
  const shouldOpen = typeof forceState === "boolean" ? forceState : !drawer.classList.contains("open");
  drawer.classList.toggle("open", shouldOpen);
  drawer.setAttribute("aria-hidden", shouldOpen ? "false" : "true");
  document.body.style.overflow = shouldOpen ? "hidden" : "";
}

function closeMobileDrawer() {
  toggleMobileDrawer(false);
}

// Directly open tool modal or navigate
function openDirectTool(event, toolIdentifier) {
  const overlay = document.getElementById("tool-modal-overlay");
  
  // Close any open dropdowns immediately
  document.querySelectorAll(".nav-item-dropdown").forEach(item => item.classList.remove("active"));

  if (overlay) {
    // We are on index page with workspace modal!
    if (event) event.preventDefault();

    let targetTool = null;
    if (typeof ALL_TOOLS_DATA !== 'undefined' && Array.isArray(ALL_TOOLS_DATA)) {
      targetTool = ALL_TOOLS_DATA.find(t => t.id === toolIdentifier || t.slug === toolIdentifier);
    }
    
    if (targetTool) {
      openToolModal(targetTool);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } else {
      // Fallback navigation
      window.location.href = `/tool/${toolIdentifier}`;
    }
  }
  // If not on index page (overlay not present), normal link navigation to /tool/<slug> happens automatically
}

// Category filtering
function initCategoryFilters() {
  const tags = document.querySelectorAll(".tools__filter .tag");
  const items = document.querySelectorAll(".tools__item");

  tags.forEach(tag => {
    tag.addEventListener("click", () => {
      tags.forEach(t => t.classList.remove("active"));
      tag.classList.add("active");
      const filter = tag.getAttribute("data-filter");

      items.forEach(item => {
        const cat = item.getAttribute("data-category") || "";
        if (filter === "all" || cat.split(" ").includes(filter)) {
          item.style.display = "flex";
        } else {
          item.style.display = "none";
        }
      });
    });
  });
}

// Live search filter
function initSearch() {
  const searchInput = document.getElementById("search-tools-input");
  if (!searchInput) return;

  searchInput.addEventListener("input", (e) => {
    const val = e.target.value.toLowerCase().trim();
    const items = document.querySelectorAll(".tools__item");

    items.forEach(item => {
      const title = item.querySelector("h3") ? item.querySelector("h3").innerText.toLowerCase() : "";
      const desc = item.querySelector(".tools__item__content") ? item.querySelector(".tools__item__content").innerText.toLowerCase() : "";
      if (!val || title.includes(val) || desc.includes(val)) {
        item.style.display = "flex";
      } else {
        item.style.display = "none";
      }
    });
  });
}

// Dark / Light Theme
function initTheme() {
  const toggleBtn = document.getElementById("theme-toggle");
  const savedTheme = localStorage.getItem("pdf_theme") || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);

  if (toggleBtn) {
    toggleBtn.innerHTML = savedTheme === "dark" ? "☀️" : "🌙";
    toggleBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("pdf_theme", next);
      toggleBtn.innerHTML = next === "dark" ? "☀️" : "🌙";
    });
  }
}

// Language dropdown
function initLanguageDropdown() {
  const langBtn = document.getElementById("lang-select-btn");
  const dropdown = document.getElementById("lang-dropdown-menu");

  if (langBtn && dropdown) {
    langBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      dropdown.classList.toggle("show");
    });

    document.addEventListener("click", () => {
      dropdown.classList.remove("show");
    });

    dropdown.querySelectorAll("a").forEach(a => {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        const code = a.getAttribute("data-lang");
        setLanguage(code);
        dropdown.classList.remove("show");
      });
    });
  }
}

// Modal handling
function initModal() {
  const overlay = document.getElementById("tool-modal-overlay");
  const closeBtn = document.getElementById("modal-close-btn");

  if (closeBtn) {
    closeBtn.addEventListener("click", closeModal);
  }

  if (overlay) {
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay) closeModal();
    });
  }
}

function openToolModal(toolData) {
  selectedTool = toolData;
  currentFiles = [];

  const overlay = document.getElementById("tool-modal-overlay");
  const title = document.getElementById("modal-tool-title");
  const desc = document.getElementById("modal-tool-desc");
  const iconWrap = document.getElementById("modal-tool-icon-wrap");
  const fileInput = document.getElementById("modal-file-input");
  const fileList = document.getElementById("modal-file-list");
  const progressBox = document.getElementById("modal-progress");
  const resultBox = document.getElementById("modal-result");
  const actionBtn = document.getElementById("btn-process-action");

  title.innerText = toolData.name;
  desc.innerText = toolData.desc;
  iconWrap.style.background = toolData.color || "#EE6C4D";

  fileInput.value = "";
  fileInput.accept = toolData.accept || ".pdf";
  fileInput.multiple = !!toolData.multiple;

  fileList.innerHTML = "";
  const dropzone = document.getElementById("modal-dropzone");
  if (dropzone) dropzone.classList.remove("has-files");
  progressBox.style.display = "none";
  resultBox.style.display = "none";
  actionBtn.disabled = true;
  actionBtn.innerText = "Process " + toolData.name;

  // Render tool-specific options
  renderToolOptions(toolData);

  overlay.classList.add("active");
  const modalBody = document.querySelector(".modal-body");
  if (modalBody) modalBody.scrollTop = 0;
  document.body.style.overflow = "hidden";
}

function closeModal() {
  const overlay = document.getElementById("tool-modal-overlay");
  if (overlay) overlay.classList.remove("active");
  document.body.style.overflow = "";
  if (translationPollTimer) {
    clearInterval(translationPollTimer);
    translationPollTimer = null;
  }
}

// Dropzone & File picker
function initDropzone() {
  const dropzone = document.getElementById("modal-dropzone");
  const fileInput = document.getElementById("modal-file-input");

  if (!dropzone || !fileInput) return;

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });

  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
  });

  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFilesSelected(Array.from(e.dataTransfer.files));
    }
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFilesSelected(Array.from(e.target.files));
    }
  });
}

function handleFilesSelected(files) {
  if (!selectedTool) return;

  if (selectedTool.multiple) {
    currentFiles = currentFiles.concat(files);
  } else {
    currentFiles = [files[0]];
  }

  updateFileListUI();

  const actionBtn = document.getElementById("btn-process-action");
  actionBtn.disabled = currentFiles.length === 0;

  // Inspect first PDF info (pages, size)
  if (currentFiles.length > 0 && currentFiles[0].name.toLowerCase().endsWith(".pdf")) {
    inspectPdfInfo(currentFiles[0]);
  }
}

function inspectPdfInfo(file) {
  const formData = new FormData();
  formData.append("file", file);

  fetch("/api/info", {
    method: "POST",
    body: formData
  })
  .then(r => r.json())
  .then(data => {
    const metaEl = document.getElementById("file-page-stat");
    if (metaEl && data.page_count) {
      metaEl.innerText = `${data.page_count} pages • ${(file.size / (1024*1024)).toFixed(2)} MB`;
      // Update end_page if translation tool
      const endPageInput = document.getElementById("trans_end_page");
      if (endPageInput && !endPageInput.value) {
        endPageInput.placeholder = `Total: ${data.page_count} pages`;
        endPageInput.value = data.page_count;
      }
    }

    // Auto-detect and configure language for Translation tool
    if (data.detected_language) {
      const srcSelect = document.getElementById("trans_source_lang");
      const targetSelect = document.getElementById("trans_target_lang");
      const langBadge = document.getElementById("detected-lang-badge");

      if (langBadge) {
        langBadge.style.display = "flex";
        langBadge.innerHTML = `🌐 <b>Detected Book Language:</b>&nbsp;<span>${data.detected_language_name} (Auto-Set as Source)</span>`;
      }

      if (srcSelect) {
        // Check if option exists in select
        let optionFound = false;
        for (let i = 0; i < srcSelect.options.length; i++) {
          if (srcSelect.options[i].value === data.detected_language) {
            srcSelect.selectedIndex = i;
            optionFound = true;
            break;
          }
        }
        if (!optionFound) {
          const opt = document.createElement("option");
          opt.value = data.detected_language;
          opt.text = `${data.detected_language_name} (Detected)`;
          opt.selected = true;
          srcSelect.add(opt);
        }
      }

      if (targetSelect) {
        // If source is English, target defaults to Hindi!
        if (data.detected_language === "en" || data.detected_language === "auto") {
          targetSelect.value = "hi";
        } else if (data.detected_language === "hi") {
          targetSelect.value = "en";
        } else {
          targetSelect.value = "hi";
        }
      }
    }
  })
  .catch(() => {});
}

function updateFileListUI() {
  const fileList = document.getElementById("modal-file-list");
  const dropzone = document.getElementById("modal-dropzone");
  fileList.innerHTML = "";

  if (dropzone) {
    if (currentFiles.length > 0) {
      dropzone.classList.add("has-files");
    } else {
      dropzone.classList.remove("has-files");
    }
  }

  const isMulti = selectedTool && !!selectedTool.multiple;

  currentFiles.forEach((file, index) => {
    const card = document.createElement("div");
    card.className = "file-preview-card";
    const sizeMb = (file.size / (1024 * 1024)).toFixed(2);

    card.innerHTML = `
      <div class="file-preview-info">
        <span style="font-size:24px;">📄</span>
        <div>
          <div class="file-preview-name">${escapeHtml(file.name)}</div>
          <div class="file-preview-meta" id="${index === 0 ? 'file-page-stat' : ''}">${sizeMb} MB</div>
        </div>
      </div>
      <div style="display:flex; align-items:center; gap:8px;">
        ${isMulti && currentFiles.length > 1 ? `
          <button type="button" class="btn-reorder" onclick="moveSelectedFile(${index}, -1)" ${index === 0 ? 'disabled' : ''} title="Move Up">▲</button>
          <button type="button" class="btn-reorder" onclick="moveSelectedFile(${index}, 1)" ${index === currentFiles.length - 1 ? 'disabled' : ''} title="Move Down">▼</button>
        ` : ''}
        <button type="button" style="background:none; border:none; color:#E5322D; font-size:18px; cursor:pointer; padding:4px;" onclick="removeSelectedFile(${index})" title="Remove">✕</button>
      </div>
    `;
    fileList.appendChild(card);
  });

  // If multi-file tool and at least one file selected, show convenient Add More button
  if (isMulti && currentFiles.length > 0) {
    const addMoreBtn = document.createElement("button");
    addMoreBtn.type = "button";
    addMoreBtn.className = "btn-add-more";
    addMoreBtn.innerHTML = `<span>➕</span> Add more PDF files`;
    addMoreBtn.onclick = () => document.getElementById("modal-file-input").click();
    fileList.appendChild(addMoreBtn);
  }
}

function moveSelectedFile(index, dir) {
  const newIndex = index + dir;
  if (newIndex < 0 || newIndex >= currentFiles.length) return;
  const temp = currentFiles[index];
  currentFiles[index] = currentFiles[newIndex];
  currentFiles[newIndex] = temp;
  updateFileListUI();
}

function removeSelectedFile(index) {
  currentFiles.splice(index, 1);
  updateFileListUI();
  const actionBtn = document.getElementById("btn-process-action");
  actionBtn.disabled = currentFiles.length === 0;
}

// Render Tool Options
function renderToolOptions(tool) {
  const container = document.getElementById("modal-tool-options");
  container.innerHTML = "";

  let html = "";

  if (tool.id === "translate") {
    html = `
      <div class="tool-options-wrap">
        <h4 style="margin-bottom:12px; font-weight:700;">🌐 Book & Document Translation Settings</h4>
        <p style="font-size:12.5px; color:var(--text-muted); margin-bottom:14px;">
          Seamlessly translates entire books from 500 to 1000+ pages without character or API limits!
        </p>

        <!-- Live Auto-Detected Language Badge -->
        <div id="detected-lang-badge" style="display:none; align-items:center; gap:6px; margin-bottom:14px; padding:10px 14px; background:#E8F5E9; border:1px solid #C8E6C9; border-radius:8px; font-size:13.5px; color:#2E7D32;">
        </div>

        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Source Language (Auto-Detected)</label>
            <select class="form-control" id="trans_source_lang">
              <option value="auto">Auto Detect</option>
              <option value="en">English</option>
              <option value="es">Español (Spanish)</option>
              <option value="fr">Français (French)</option>
              <option value="de">Deutsch (German)</option>
              <option value="hi">हिन्दी (Hindi)</option>
              <option value="zh-CN">中文 (Simplified)</option>
              <option value="ja">日本語 (Japanese)</option>
              <option value="ar">العربية (Arabic)</option>
              <option value="ru">Русский (Russian)</option>
              <option value="pt">Português (Portuguese)</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Target Language (Convert Into)</label>
            <select class="form-control" id="trans_target_lang">
              <option value="hi" selected>हिन्दी (Hindi)</option>
              <option value="en">English</option>
              <option value="es">Español (Spanish)</option>
              <option value="fr">Français (French)</option>
              <option value="de">Deutsch (German)</option>
              <option value="it">Italiano (Italian)</option>
              <option value="pt">Português (Portuguese)</option>
              <option value="ru">Русский (Russian)</option>
              <option value="zh-CN">中文 (Simplified Chinese)</option>
              <option value="ja">日本語 (Japanese)</option>
              <option value="ko">한국어 (Korean)</option>
              <option value="ar">العربية (Arabic)</option>
              <option value="bn">বাংলা (Bengali)</option>
              <option value="ur">اردو (Urdu)</option>
              <option value="tr">Türkçe (Turkish)</option>
            </select>
          </div>
        </div>
        <div class="form-row" style="margin-top:10px;">
          <div class="form-group">
            <label class="form-label">Start Page</label>
            <input type="number" class="form-control" id="trans_start_page" value="1" min="1">
          </div>
          <div class="form-group">
            <label class="form-label">End Page (Leave empty for entire book)</label>
            <input type="number" class="form-control" id="trans_end_page" min="1" placeholder="All pages (e.g. 500)">
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "split") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Split Mode</label>
          <select class="form-control" id="split_mode" onchange="toggleSplitInputs(this.value)">
            <option value="ranges">Extract by Custom Page Ranges (e.g. 1-10, 25-50)</option>
            <option value="chunks">Split Every N Pages</option>
            <option value="all">Split Every Page into a Separate PDF</option>
          </select>
        </div>
        <div class="form-group" id="split_range_wrap">
          <label class="form-label">Page Ranges</label>
          <input type="text" class="form-control" id="split_ranges" value="1-5" placeholder="e.g. 1-10, 15, 20-50">
        </div>
        <div class="form-group" id="split_chunk_wrap" style="display:none;">
          <label class="form-label">Pages per chunk</label>
          <input type="number" class="form-control" id="split_chunk" value="10" min="1">
        </div>
      </div>
    `;
  } else if (tool.id === "remove-pages" || tool.id === "extract-pages") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Page Numbers (1-indexed)</label>
          <input type="text" class="form-control" id="pages_selection" placeholder="e.g. 1, 3, 5-10, 25">
        </div>
      </div>
    `;
  } else if (tool.id === "compress") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Compression Level</label>
          <select class="form-control" id="compress_level">
            <option value="recommended" selected>Recommended Compression (High quality, great size reduction)</option>
            <option value="extreme">Extreme Compression (Maximum size reduction, up to 90% smaller)</option>
            <option value="low">Low Compression (Highest vector fidelity, light compression)</option>
          </select>
        </div>
      </div>
    `;
  } else if (tool.id === "rotate") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Rotation Angle</label>
            <select class="form-control" id="rotate_degrees">
              <option value="90">90° Clockwise</option>
              <option value="180">180° Half Turn</option>
              <option value="270">270° Counter-Clockwise</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Pages to Rotate</label>
            <input type="text" class="form-control" id="rotate_pages" value="all" placeholder="'all' or '1, 3, 5-10'">
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "watermark") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Watermark Text</label>
          <input type="text" class="form-control" id="watermark_text" value="CONFIDENTIAL">
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Opacity (0.1 to 1.0)</label>
            <input type="number" class="form-control" id="watermark_opacity" value="0.3" min="0.1" max="1.0" step="0.1">
          </div>
          <div class="form-group">
            <label class="form-label">Angle (Degrees)</label>
            <input type="number" class="form-control" id="watermark_angle" value="45">
          </div>
          <div class="form-group">
            <label class="form-label">Font Size</label>
            <input type="number" class="form-control" id="watermark_size" value="48">
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "page-number") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Format Template</label>
            <select class="form-control" id="pagenum_format">
              <option value="Page {n} of {total}">Page {n} of {total}</option>
              <option value="{n} / {total}">{n} / {total}</option>
              <option value="{n}">{n}</option>
              <option value="- {n} -">- {n} -</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Position</label>
            <select class="form-control" id="pagenum_pos">
              <option value="bottom-center" selected>Bottom Center</option>
              <option value="bottom-right">Bottom Right</option>
              <option value="bottom-left">Bottom Left</option>
              <option value="top-right">Top Right</option>
              <option value="top-center">Top Center</option>
            </select>
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "header-footer") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Header Text (Top)</label>
          <input type="text" class="form-control" id="hf_header_text" value="Document Title • Confidential">
        </div>
        <div class="form-group">
          <label class="form-label">Footer Text (Bottom)</label>
          <input type="text" class="form-control" id="hf_footer_text" value="All Rights Reserved • 2026">
        </div>
      </div>
    `;
  } else if (tool.id === "crop") {
    html = `
      <div class="tool-options-wrap">
        <label class="form-label">Trim Margins (Points: 72 pt = 1 inch)</label>
        <div class="form-row">
          <div class="form-group"><input type="number" class="form-control" id="crop_top" placeholder="Top (pt)" value="0"></div>
          <div class="form-group"><input type="number" class="form-control" id="crop_bottom" placeholder="Bottom (pt)" value="0"></div>
          <div class="form-group"><input type="number" class="form-control" id="crop_left" placeholder="Left (pt)" value="0"></div>
          <div class="form-group"><input type="number" class="form-control" id="crop_right" placeholder="Right (pt)" value="0"></div>
        </div>
      </div>
    `;
  } else if (tool.id === "protect") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Document Password</label>
          <input type="password" class="form-control" id="protect_password" placeholder="Enter strong password">
        </div>
      </div>
    `;
  } else if (tool.id === "unlock") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Password (Leave blank if removing permissions only)</label>
          <input type="password" class="form-control" id="unlock_password" placeholder="Enter password to unlock">
        </div>
      </div>
    `;
  } else if (tool.id === "sign") {
    html = `
      <div class="tool-options-wrap">
        <label class="form-label">Draw Signature on Canvas</label>
        <canvas id="signature-pad-canvas"></canvas>
        <div style="display:flex; justify-content:space-between; margin-top:8px;">
          <button type="button" class="tag" onclick="clearSignatureCanvas()">Clear Canvas</button>
          <span style="font-size:12px; color:var(--text-muted);">Sign with finger or mouse</span>
        </div>
        <div class="form-row" style="margin-top:12px;">
          <div class="form-group">
            <label class="form-label">Page to Sign</label>
            <input type="number" class="form-control" id="sign_page_num" value="1" min="1">
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "redact") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Keywords to Blackout (comma-separated)</label>
          <input type="text" class="form-control" id="redact_keywords" placeholder="e.g. John Doe, Confidential, Secret, AC-9481">
        </div>
        <div class="form-group">
          <label class="form-label">Automatic Pattern Detection</label>
          <div style="display:flex; gap:16px; flex-wrap:wrap; font-size:13px; margin-top:6px;">
            <label><input type="checkbox" id="pat_email" checked> Email Addresses</label>
            <label><input type="checkbox" id="pat_phone" checked> Phone Numbers</label>
            <label><input type="checkbox" id="pat_ssn"> SSN / IDs</label>
            <label><input type="checkbox" id="pat_card"> Credit Cards</label>
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "pdf-analytics") {
    html = `
      <div class="tool-options-wrap">
        <p style="font-size:13px; color:var(--text-muted);">Click 'Analyze' to compute exact page counts, word count, estimated reading time, and dominant vocabulary keywords.</p>
      </div>
    `;
  } else if (tool.id === "summarize") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Summary Depth (विस्तार)</label>
            <select class="form-control" id="summary_depth">
              <option value="executive" selected>Comprehensive Executive Summary (विस्तृत सारांश)</option>
              <option value="detailed">In-Depth & Chapter Highlights (अध्याय अनुसार)</option>
              <option value="quick">Quick Key Takeaways (संक्षिप्त बुलेट पॉइंट्स)</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Output Language (भाषा)</label>
            <select class="form-control" id="summary_lang">
              <option value="en" selected>English</option>
              <option value="hi">हिन्दी (Hindi)</option>
              <option value="es">Español (Spanish)</option>
              <option value="fr">Français (French)</option>
              <option value="de">Deutsch (German)</option>
              <option value="it">Italiano (Italian)</option>
              <option value="pt">Português (Portuguese)</option>
              <option value="ru">Русский (Russian)</option>
              <option value="ja">日本語 (Japanese)</option>
              <option value="ko">한국어 (Korean)</option>
              <option value="zh-cn">中文 (简体 - Chinese Simplified)</option>
              <option value="zh-tw">中文 (繁體 - Chinese Traditional)</option>
              <option value="ar">العربية (Arabic)</option>
              <option value="bn">বাংলা (Bengali)</option>
              <option value="ur">اردو (Urdu)</option>
              <option value="tr">Türkçe (Turkish)</option>
              <option value="vi">Tiếng Việt (Vietnamese)</option>
              <option value="id">Bahasa Indonesia</option>
              <option value="pl">Polski (Polish)</option>
              <option value="nl">Nederlands (Dutch)</option>
              <option value="sv">Svenska (Swedish)</option>
              <option value="th">ภาษาไทย (Thai)</option>
              <option value="el">Ελληνικά (Greek)</option>
              <option value="he">עברית (Hebrew)</option>
              <option value="sw">Kiswahili (Swahili)</option>
            </select>
          </div>
        </div>
        <p style="font-size:12.5px; color:var(--text-muted); margin-top:8px;">
          ⚡ Extracts complete, un-truncated executive summaries, key lessons, and chapter points from 1 to 1000+ page documents.
        </p>
      </div>
    `;
  } else if (tool.id === "chat-pdf") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Ask a Question about this PDF</label>
          <input type="text" class="form-control" id="qa_question" placeholder="e.g. What is the conclusion of Chapter 4?">
        </div>
      </div>
    `;
  } else if (tool.id === "organize") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Custom Page Order / Sequence</label>
          <input type="text" class="form-control" id="organize_order" placeholder="e.g. 3, 1, 2, 4 or 1-3, 5 (Leave empty to keep all pages)">
          <small style="color:var(--text-muted); font-size:12px; margin-top:4px; display:block;">Enter comma-separated page numbers or ranges to reorder and filter pages.</small>
        </div>
      </div>
    `;
  } else if (tool.id === "ocr") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Document Language for OCR</label>
          <select class="form-control" id="ocr_lang">
            <option value="eng" selected>English (eng)</option>
            <option value="hin">Hindi (hin)</option>
            <option value="spa">Spanish (spa)</option>
            <option value="fra">French (fra)</option>
            <option value="deu">German (deu)</option>
            <option value="ita">Italian (ita)</option>
          </select>
          <small style="color:var(--text-muted); font-size:12px; margin-top:4px; display:block;">Generates and embeds a searchable text layer into scanned or image documents.</small>
        </div>
      </div>
    `;
  } else if (tool.id === "edit-pdf") {
    html = `
      <div class="tool-options-wrap">
        <div class="form-group">
          <label class="form-label">Text to Add / Stamp</label>
          <input type="text" class="form-control" id="edit_text" placeholder="e.g. APPROVED - 2026 or Confidential Note">
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Page Number</label>
            <input type="number" class="form-control" id="edit_page" value="1" min="1">
          </div>
          <div class="form-group">
            <label class="form-label">Font Size</label>
            <input type="number" class="form-control" id="edit_font_size" value="14" min="8" max="72">
          </div>
        </div>
      </div>
    `;
  } else if (tool.id === "pdf-forms") {
    html = `
      <div class="tool-options-wrap">
        <p style="font-size:13px; color:var(--text-muted);">
          Interactive PDF Form processing automatically fills and standardizes form fields across all document pages.
        </p>
      </div>
    `;
  }

  container.innerHTML = html;

  if (tool.id === "sign") {
    setTimeout(initSignaturePad, 50);
  }
}

function toggleSplitInputs(val) {
  const rangeWrap = document.getElementById("split_range_wrap");
  const chunkWrap = document.getElementById("split_chunk_wrap");
  if (val === "ranges") {
    rangeWrap.style.display = "block";
    chunkWrap.style.display = "none";
  } else if (val === "chunks") {
    rangeWrap.style.display = "none";
    chunkWrap.style.display = "block";
  } else {
    rangeWrap.style.display = "none";
    chunkWrap.style.display = "none";
  }
}

// Signature pad
function initSignaturePad() {
  signatureCanvas = document.getElementById("signature-pad-canvas");
  if (!signatureCanvas) return;

  signatureCtx = signatureCanvas.getContext("2d");
  const rect = signatureCanvas.getBoundingClientRect();
  signatureCanvas.width = rect.width || 600;
  signatureCanvas.height = rect.height || 180;

  signatureCtx.strokeStyle = "#1A1A24";
  signatureCtx.lineWidth = 2.5;
  signatureCtx.lineCap = "round";
  signatureCtx.lineJoin = "round";

  function getPos(e) {
    const r = signatureCanvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    return {
      x: clientX - r.left,
      y: clientY - r.top
    };
  }

  function startDraw(e) {
    isDrawing = true;
    const p = getPos(e);
    signatureCtx.beginPath();
    signatureCtx.moveTo(p.x, p.y);
  }

  function draw(e) {
    if (!isDrawing) return;
    e.preventDefault();
    const p = getPos(e);
    signatureCtx.lineTo(p.x, p.y);
    signatureCtx.stroke();
  }

  function stopDraw() {
    isDrawing = false;
  }

  signatureCanvas.addEventListener("mousedown", startDraw);
  signatureCanvas.addEventListener("mousemove", draw);
  signatureCanvas.addEventListener("mouseup", stopDraw);
  signatureCanvas.addEventListener("mouseleave", stopDraw);

  signatureCanvas.addEventListener("touchstart", startDraw, { passive: false });
  signatureCanvas.addEventListener("touchmove", draw, { passive: false });
  signatureCanvas.addEventListener("touchend", stopDraw);
}

function clearSignatureCanvas() {
  if (signatureCanvas && signatureCtx) {
    signatureCtx.clearRect(0, 0, signatureCanvas.width, signatureCanvas.height);
  }
}

// Processing Action
function executeToolAction() {
  if (!selectedTool || currentFiles.length === 0) return;

  const progressBox = document.getElementById("modal-progress");
  const resultBox = document.getElementById("modal-result");
  const actionBtn = document.getElementById("btn-process-action");
  const progressBarFill = document.getElementById("progress-bar-fill");
  const progressPercent = document.getElementById("progress-percent");
  const progressText = document.getElementById("progress-status-text");

  progressBox.style.display = "block";
  resultBox.style.display = "none";
  actionBtn.disabled = true;

  progressBarFill.style.width = "20%";
  progressPercent.innerText = "20%";
  progressText.innerText = "Uploading document...";

  // 1. Book Translation tool
  if (selectedTool.id === "translate") {
    const formData = new FormData();
    formData.append("file", currentFiles[0]);
    formData.append("source_lang", document.getElementById("trans_source_lang").value);
    formData.append("target_lang", document.getElementById("trans_target_lang").value);
    formData.append("start_page", document.getElementById("trans_start_page").value || 1);
    const endP = document.getElementById("trans_end_page").value;
    if (endP) formData.append("end_page", endP);

    fetch("/api/translate/start", {
      method: "POST",
      body: formData
    })
    .then(r => r.json())
    .then(res => {
      if (res.error) throw new Error(res.error);
      const jobId = res.job_id;
      pollTranslationProgress(jobId);
    })
    .catch(err => {
      alert("Error: " + err.message);
      progressBox.style.display = "none";
      actionBtn.disabled = false;
    });
    return;
  }

  // 2. Intelligence tools (Analytics, Summarize, QA)
  if (selectedTool.id === "pdf-analytics") {
    const formData = new FormData();
    formData.append("file", currentFiles[0]);
    fetch("/api/analytics", { method: "POST", body: formData })
    .then(r => r.json())
    .then(data => {
      showAnalyticsResult(data);
    })
    .catch(err => alert("Error: " + err.message));
    return;
  }

  if (selectedTool.id === "summarize") {
    const formData = new FormData();
    formData.append("file", currentFiles[0]);
    const depthEl = document.getElementById("summary_depth");
    const langEl = document.getElementById("summary_lang");
    if (depthEl) formData.append("depth", depthEl.value);
    if (langEl) formData.append("lang", langEl.value);

    const progressBox = document.getElementById("modal-progress");
    if (progressBox) {
      progressBox.style.display = "block";
      document.getElementById("progress-status-title").innerText = "Analyzing & Synthesizing Document...";
      document.getElementById("progress-percent").innerText = "40%";
    }

    fetch("/api/summarize", { method: "POST", body: formData })
    .then(r => r.json())
    .then(data => {
      showSummaryResult(data);
    })
    .catch(err => {
      if (progressBox) progressBox.style.display = "none";
      alert("Error: " + err.message);
    });
    return;
  }

  if (selectedTool.id === "chat-pdf") {
    const formData = new FormData();
    formData.append("file", currentFiles[0]);
    formData.append("question", document.getElementById("qa_question").value || "Summary");
    fetch("/api/qa", { method: "POST", body: formData })
    .then(r => r.json())
    .then(data => {
      showQaResult(data);
    })
    .catch(err => alert("Error: " + err.message));
    return;
  }

  // 3. Standard tools
  const formData = new FormData();
  formData.append("tool_id", selectedTool.id);
  currentFiles.forEach(f => formData.append("files", f));

  // Append parameters
  if (selectedTool.id === "split") {
    formData.append("mode", document.getElementById("split_mode").value);
    formData.append("ranges", document.getElementById("split_ranges").value);
    formData.append("chunk_size", document.getElementById("split_chunk").value);
  } else if (selectedTool.id === "remove-pages" || selectedTool.id === "extract-pages") {
    formData.append("pages", document.getElementById("pages_selection").value);
  } else if (selectedTool.id === "compress") {
    formData.append("level", document.getElementById("compress_level").value);
  } else if (selectedTool.id === "rotate") {
    formData.append("degrees", document.getElementById("rotate_degrees").value);
    formData.append("pages", document.getElementById("rotate_pages").value);
  } else if (selectedTool.id === "watermark") {
    formData.append("text", document.getElementById("watermark_text").value);
    formData.append("opacity", document.getElementById("watermark_opacity").value);
    formData.append("angle", document.getElementById("watermark_angle").value);
    formData.append("font_size", document.getElementById("watermark_size").value);
  } else if (selectedTool.id === "page-number") {
    formData.append("format", document.getElementById("pagenum_format").value);
    formData.append("position", document.getElementById("pagenum_pos").value);
  } else if (selectedTool.id === "header-footer") {
    formData.append("header_text", document.getElementById("hf_header_text").value);
    formData.append("footer_text", document.getElementById("hf_footer_text").value);
  } else if (selectedTool.id === "crop") {
    formData.append("margin_top", document.getElementById("crop_top").value);
    formData.append("margin_bottom", document.getElementById("crop_bottom").value);
    formData.append("margin_left", document.getElementById("crop_left").value);
    formData.append("margin_right", document.getElementById("crop_right").value);
  } else if (selectedTool.id === "protect") {
    formData.append("password", document.getElementById("protect_password").value);
  } else if (selectedTool.id === "unlock") {
    formData.append("password", document.getElementById("unlock_password").value);
  } else if (selectedTool.id === "sign") {
    formData.append("signature_data", signatureCanvas.toDataURL("image/png"));
    formData.append("page_num", document.getElementById("sign_page_num").value);
  } else if (selectedTool.id === "redact") {
    formData.append("keywords", document.getElementById("redact_keywords").value);
    const pats = [];
    if (document.getElementById("pat_email").checked) pats.push("email");
    if (document.getElementById("pat_phone").checked) pats.push("phone");
    if (document.getElementById("pat_ssn").checked) pats.push("ssn");
    if (document.getElementById("pat_card").checked) pats.push("card");
    formData.append("patterns", pats.join(","));
  } else if (selectedTool.id === "organize") {
    const orgEl = document.getElementById("organize_order");
    if (orgEl) formData.append("order", orgEl.value);
  } else if (selectedTool.id === "ocr") {
    const ocrEl = document.getElementById("ocr_lang");
    if (ocrEl) formData.append("language", ocrEl.value);
  } else if (selectedTool.id === "edit-pdf") {
    const editTxt = document.getElementById("edit_text");
    const editPg = document.getElementById("edit_page");
    const editSz = document.getElementById("edit_font_size");
    if (editTxt) formData.append("text", editTxt.value);
    if (editPg) formData.append("page_num", editPg.value || 1);
    if (editSz) formData.append("font_size", editSz.value || 14);
  }

  progressBarFill.style.width = "65%";
  progressPercent.innerText = "65%";
  progressText.innerText = "Processing pages...";

  fetch("/api/process", {
    method: "POST",
    body: formData
  })
  .then(r => r.json())
  .then(data => {
    if (data.error) throw new Error(data.error);

    progressBarFill.style.width = "100%";
    progressPercent.innerText = "100%";
    progressText.innerText = "Done!";

    setTimeout(() => {
      progressBox.style.display = "none";
      showDownloadResult(data);
      actionBtn.disabled = false;
    }, 400);
  })
  .catch(err => {
    alert("Processing error: " + err.message);
    progressBox.style.display = "none";
    actionBtn.disabled = false;
  });
}

function pollTranslationProgress(jobId) {
  const progressBarFill = document.getElementById("progress-bar-fill");
  const progressPercent = document.getElementById("progress-percent");
  const progressText = document.getElementById("progress-status-text");

  translationPollTimer = setInterval(() => {
    fetch(`/api/translate/status/${jobId}`)
      .then(r => r.json())
      .then(job => {
        if (job.status === "in_progress" || job.status === "queued") {
          const pct = job.percent || 5;
          progressBarFill.style.width = `${pct}%`;
          progressPercent.innerText = `${pct}%`;
          progressText.innerText = `⚡ High-Speed Translation: Page ${job.current_page || 0} of ${job.total_pages || '...'} (${pct}%) • Parallel Engine`;
        } else if (job.status === "completed") {
          clearInterval(translationPollTimer);
          progressBarFill.style.width = "100%";
          progressPercent.innerText = "100%";
          progressText.innerText = `Book translation of ${job.total_pages} pages completed!`;

          setTimeout(() => {
            document.getElementById("modal-progress").style.display = "none";
            showDownloadResult({
              download_url: job.download_url,
              filename: `Translated_${job.target_lang}.pdf`,
              success_msg: `Successfully translated ${job.total_pages} pages book!`
            });
            document.getElementById("btn-process-action").disabled = false;
          }, 500);
        } else if (job.status === "error") {
          clearInterval(translationPollTimer);
          alert("Translation error: " + (job.error_message || "Unknown"));
          document.getElementById("modal-progress").style.display = "none";
          document.getElementById("btn-process-action").disabled = false;
        }
      })
      .catch(() => {});
  }, 1000);
}

function showDownloadResult(data) {
  const resultBox = document.getElementById("modal-result");
  resultBox.classList.remove("is-ai-result");
  const downloadBtn = document.getElementById("btn-download-result");
  const meta = document.getElementById("result-meta-info");

  downloadBtn.href = data.download_url;
  downloadBtn.setAttribute("download", data.filename || "result.pdf");
  downloadBtn.style.display = "inline-flex";

  let metaText = data.success_msg || "Document processed successfully with 100% precision.";
  if (data.saved_percent) {
    metaText += ` Reduced file size by ${data.saved_percent}%!`;
  }
  meta.innerText = metaText;

  resultBox.style.display = "block";
}

function showAnalyticsResult(data) {
  const resultBox = document.getElementById("modal-result");
  resultBox.classList.add("is-ai-result");
  const meta = document.getElementById("result-meta-info");
  const downloadBtn = document.getElementById("btn-download-result");
  downloadBtn.style.display = "none";

  let kwHtml = data.top_keywords.map(k => `<span class="cap-badge">${k.word} (${k.count})</span>`).join(" ");

  resultBox.innerHTML = `
    <h3 class="result-success-title">📊 PDF Analytics Report</h3>
    <div style="text-align:left; margin-top:16px; font-size:14px; line-height:1.7;">
      <div><b>Total Pages:</b> ${data.page_count}</div>
      <div><b>Total Words:</b> ${data.word_count.toLocaleString()}</div>
      <div><b>Total Characters:</b> ${data.char_count.toLocaleString()}</div>
      <div><b>Estimated Reading Time:</b> ${data.reading_time_minutes} minutes</div>
      <div><b>Embedded Images:</b> ${data.image_count}</div>
      <div style="margin-top:12px;"><b>Dominant Keywords:</b><br><div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:6px;">${kwHtml}</div></div>
    </div>
  `;
  resultBox.style.display = "block";
  document.getElementById("modal-progress").style.display = "none";
  document.getElementById("btn-process-action").disabled = false;
}

function showSummaryResult(data) {
  const resultBox = document.getElementById("modal-result");
  const downloadBtn = document.getElementById("btn-download-result");
  downloadBtn.style.display = "none";
  resultBox.classList.add("is-ai-result");

  const title = data.title || "Document Overview";
  const pages = data.page_count || 1;
  const words = data.word_count || 0;
  const readTime = data.reading_time_minutes || 1;

  // Executive summary paragraphs
  let execHtml = "";
  if (data.executive_summary) {
    const paras = data.executive_summary.split(/\n\n+/);
    execHtml = paras.map(p => `<p class="ai-summary-paragraph">${escapeHtml(p.trim())}</p>`).join("");
  } else if (data.summary) {
    execHtml = `<p class="ai-summary-paragraph">${escapeHtml(data.summary)}</p>`;
  }

  // Key takeaways
  let takeawaysHtml = "";
  if (data.key_takeaways && Array.isArray(data.key_takeaways) && data.key_takeaways.length > 0) {
    takeawaysHtml = data.key_takeaways.map((item, idx) => `
      <div class="ai-takeaway-item">
        <b>${idx + 1}. ${escapeHtml(item.title)}</b>
        <span>${escapeHtml(item.point)}</span>
      </div>
    `).join("");
  } else if (data.key_points && Array.isArray(data.key_points)) {
    takeawaysHtml = data.key_points.map((pt, idx) => `
      <div class="ai-takeaway-item">
        <b>${idx + 1}. Key Insight</b>
        <span>${escapeHtml(pt)}</span>
      </div>
    `).join("");
  }

  // Chapter summaries if present
  let chaptersHtml = "";
  if (data.chapter_summaries && Array.isArray(data.chapter_summaries) && data.chapter_summaries.length > 0) {
    const chList = data.chapter_summaries.map(ch => `
      <div class="ai-chapter-item">
        <strong style="color:var(--primary); display:block; margin-bottom:3px;">${escapeHtml(ch.chapter)}</strong>
        <span style="color:var(--text-muted);">${escapeHtml(ch.summary)}</span>
      </div>
    `).join("");
    chaptersHtml = `
      <div style="margin-top:22px;">
        <div class="ai-section-title">📖 Chapter-by-Chapter Highlights (अध्याय सारांश)</div>
        <div style="display:flex; flex-direction:column; gap:8px;">${chList}</div>
      </div>
    `;
  }

  resultBox.innerHTML = `
    <div class="ai-summary-container">
      <div class="ai-doc-header">
        <div>
          <div style="font-size:12px; font-weight:800; text-transform:uppercase; color:var(--primary); letter-spacing:0.5px;">AI EXECUTIVE SUMMARY & ANALYSIS</div>
          <h3 class="ai-doc-title">${escapeHtml(title)}</h3>
        </div>
        <div class="ai-meta-badges">
          <span class="ai-meta-badge">📄 ${pages} Pages Analyzed</span>
          <span class="ai-meta-badge">📝 ${words.toLocaleString()} Words</span>
          <span class="ai-meta-badge">⏱️ ~${readTime} min read</span>
        </div>
      </div>

      <div class="ai-section-title">💡 Comprehensive Executive Summary (विस्तृत सारांश)</div>
      <div class="ai-summary-box">
        ${execHtml}
      </div>

      <div class="ai-section-title">🎯 Core Takeaways & Key Lessons (मुख्य बिंदु)</div>
      <div class="ai-takeaways-list">
        ${takeawaysHtml}
      </div>

      ${chaptersHtml}

      <div class="ai-actions-bar">
        <button type="button" class="btn-ai-action" onclick="copyAiSummary()">
          📋 Copy Full Summary
        </button>
        <button type="button" class="btn-ai-action" onclick="downloadAiSummaryTxt()">
          📥 Download Summary (.txt)
        </button>
      </div>
    </div>
  `;

  resultBox.style.display = "block";
  document.getElementById("modal-progress").style.display = "none";
  document.getElementById("btn-process-action").disabled = false;

  window.LATEST_AI_SUMMARY = data;
}

function copyAiSummary() {
  if (!window.LATEST_AI_SUMMARY) return;
  const d = window.LATEST_AI_SUMMARY;
  let text = `AI EXECUTIVE SUMMARY: ${d.title}\n`;
  text += `Pages: ${d.page_count} | Words: ${d.word_count}\n\n`;
  text += `--- EXECUTIVE SUMMARY ---\n${d.executive_summary || d.summary}\n\n`;
  text += `--- KEY TAKEAWAYS ---\n`;
  if (d.key_takeaways) {
    d.key_takeaways.forEach((t, i) => {
      text += `${i+1}. ${t.title}: ${t.point}\n`;
    });
  } else if (d.key_points) {
    d.key_points.forEach((p, i) => {
      text += `${i+1}. ${p}\n`;
    });
  }
  if (d.chapter_summaries && d.chapter_summaries.length > 0) {
    text += `\n--- CHAPTER HIGHLIGHTS ---\n`;
    d.chapter_summaries.forEach(c => {
      text += `[${c.chapter}]\n${c.summary}\n\n`;
    });
  }
  navigator.clipboard.writeText(text).then(() => {
    alert("Executive Summary & Takeaways copied to clipboard!");
  }).catch(() => {
    alert("Summary copied!");
  });
}

function downloadAiSummaryTxt() {
  if (!window.LATEST_AI_SUMMARY) return;
  const d = window.LATEST_AI_SUMMARY;
  let text = `AI EXECUTIVE SUMMARY: ${d.title}\n`;
  text += `Pages: ${d.page_count} | Words: ${d.word_count}\n\n`;
  text += `--- EXECUTIVE SUMMARY ---\n${d.executive_summary || d.summary}\n\n`;
  text += `--- KEY TAKEAWAYS ---\n`;
  if (d.key_takeaways) {
    d.key_takeaways.forEach((t, i) => {
      text += `${i+1}. ${t.title}:\n${t.point}\n\n`;
    });
  } else if (d.key_points) {
    d.key_points.forEach((p, i) => {
      text += `${i+1}. ${p}\n\n`;
    });
  }
  if (d.chapter_summaries && d.chapter_summaries.length > 0) {
    text += `--- CHAPTER HIGHLIGHTS ---\n`;
    d.chapter_summaries.forEach(c => {
      text += `[${c.chapter}]\n${c.summary}\n\n`;
    });
  }
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${(d.title || "document").replace(/\s+/g, '_')}_summary.txt`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

function formatMarkdownToHtml(text) {
  if (!text) return "";
  let html = escapeHtml(text);
  // Bold **text**
  html = html.replace(/\*\*(.*?)\*\*/g, '<b>$1</b>');
  // Line breaks
  html = html.replace(/\n/g, '<br>');
  return html;
}

function showQaResult(data) {
  const resultBox = document.getElementById("modal-result");
  resultBox.classList.add("is-ai-result");
  const downloadBtn = document.getElementById("btn-download-result");
  if (downloadBtn) downloadBtn.style.display = "none";
  const formattedAnswer = formatMarkdownToHtml(data.answer);

  resultBox.innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
      <h3 class="result-success-title" style="margin:0;">💬 Document Q&A Answer</h3>
      <button class="btn btn-secondary btn-sm" onclick="copyQaAnswer()" style="padding:4px 10px; font-size:12px;">📋 Copy Answer</button>
    </div>
    <div style="text-align:left; font-size:14px;">
      <div id="qa-answer-content" style="background:var(--card-bg); padding:16px; border-radius:10px; border:1px solid var(--border-color); line-height:1.75; color:var(--text-color); box-shadow:0 1px 3px rgba(0,0,0,0.05); font-size:14.5px;">
        ${formattedAnswer}
      </div>
      <div style="margin-top:16px; padding-top:14px; border-top:1px dashed var(--border-color);">
        <label style="font-weight:600; font-size:13.5px; margin-bottom:6px; display:block;">💬 Ask another question about this PDF:</label>
        <div style="display:flex; gap:8px;">
          <input type="text" id="followup_qa_input" class="form-control" placeholder="Ask another question in Hindi, Hinglish, or English..." style="flex:1;" onkeydown="if(event.key==='Enter') submitFollowupQa()">
          <button class="btn btn-primary" id="btn_followup_ask" onclick="submitFollowupQa()" style="padding:6px 16px;">Ask</button>
        </div>
      </div>
    </div>
  `;
  resultBox.style.display = "block";
  document.getElementById("modal-progress").style.display = "none";
  document.getElementById("btn-process-action").disabled = false;
}

function submitFollowupQa() {
  const input = document.getElementById("followup_qa_input");
  if (!input || !input.value.trim()) return;
  const qVal = input.value.trim();
  const mainInput = document.getElementById("qa_question");
  if (mainInput) mainInput.value = qVal;
  executeToolAction();
}

function copyQaAnswer() {
  const el = document.getElementById("qa-answer-content");
  if (el) {
    navigator.clipboard.writeText(el.innerText).then(() => {
      alert("Answer copied to clipboard!");
    });
  }
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.innerText = text;
  return div.innerHTML;
}
