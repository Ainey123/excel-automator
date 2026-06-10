document.addEventListener("DOMContentLoaded", () => {
    // Elements
    const settingsForm = document.getElementById("settingsForm");
    const gmailAddress = document.getElementById("gmailAddress");
    const appPassword = document.getElementById("appPassword");
    const excelPath = document.getElementById("excelPath");
    const syncDays = document.getElementById("syncDays");
    const searchQuery = document.getElementById("searchQuery");
    
    const scanBtn = document.getElementById("scanBtn");
    const syncAllBtn = document.getElementById("syncAllBtn");
    const selectedCountSpan = document.getElementById("selectedCount");
    const selectAllCheckbox = document.getElementById("selectAllCheckbox");
    
    const statPending = document.getElementById("statPending");
    const statSynced = document.getElementById("statSynced");
    
    const infoAlert = document.getElementById("infoAlert");
    const infoAlertText = document.getElementById("infoAlertText");
    const emptyQueue = document.getElementById("emptyQueue");
    const matchesList = document.getElementById("matchesList");
    
    const loadingOverlay = document.getElementById("loadingOverlay");
    const loadingText = document.getElementById("loadingText");
    const toast = document.getElementById("toast");
    
    let activeMatches = [];
    let syncedCountToday = 0;

    // Load Settings
    async function loadSettings() {
        showLoading("Loading settings...");
        try {
            const res = await fetch("/api/settings");
            const data = await res.json();
            
            gmailAddress.value = data.gmail_address || "";
            appPassword.value = data.app_password || "";
            excelPath.value = data.excel_file_path || "Customer Complaints & Payment Status 2026 ainy14.xlsx";
            syncDays.value = data.last_sync_days || 30;
            searchQuery.value = data.search_query || "subject:(PO OR \"Purchase Order\" OR payment OR invoice)";
        } catch (err) {
            showToast("Failed to load configuration", "error");
        } finally {
            hideLoading();
        }
    }

    // Save Settings
    settingsForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showLoading("Saving configuration...");
        
        const settings = {
            gmail_address: gmailAddress.value.trim(),
            app_password: appPassword.value.trim(),
            excel_file_path: excelPath.value.trim(),
            last_sync_days: parseInt(syncDays.value),
            search_query: searchQuery.value.trim()
        };

        try {
            const res = await fetch("/api/settings", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(settings)
            });
            const data = await res.json();
            
            if (data.success) {
                showToast("Configuration saved successfully", "success");
                loadSettings(); // Reload to mask password if it was entered new
            } else {
                showToast(data.error || "Failed to save configuration", "error");
            }
        } catch (err) {
            showToast("Network error saving configuration", "error");
        } finally {
            hideLoading();
        }
    });

    // Scan Gmail
    scanBtn.addEventListener("click", async () => {
        showLoading("Scanning Gmail Inbox for PO matches... This might take a few moments.");
        try {
            const res = await fetch("/api/scan", { method: "POST" });
            const data = await res.json();
            
            if (data.success) {
                activeMatches = data.matches || [];
                renderMatches();
                showToast(`Scan complete. Found ${activeMatches.length} matching records.`, "success");
            } else {
                showToast(data.error || "Failed to scan Gmail", "error");
            }
        } catch (err) {
            showToast("Network error scanning Gmail", "error");
        } finally {
            hideLoading();
        }
    });

    // Render Match Queue
    function renderMatches() {
        matchesList.innerHTML = "";
        
        if (activeMatches.length === 0) {
            emptyQueue.classList.remove("hidden");
            selectAllCheckbox.disabled = true;
            selectAllCheckbox.checked = false;
            syncAllBtn.disabled = true;
            statPending.textContent = "0";
            return;
        }

        emptyQueue.classList.add("hidden");
        selectAllCheckbox.disabled = false;
        statPending.textContent = activeMatches.length;

        activeMatches.forEach((match, index) => {
            const card = document.createElement("div");
            card.className = "match-card";
            card.dataset.index = index;

            card.innerHTML = `
                <div class="match-select-cell">
                    <input type="checkbox" class="match-select-checkbox" data-index="${index}">
                </div>
                <div class="email-details">
                    <div class="email-header-info">
                        <span class="email-sender" title="${escapeHtml(match.email_sender)}"><i class="fa-solid fa-user"></i> ${escapeHtml(match.email_sender)}</span>
                        <span>•</span>
                        <span>${escapeHtml(match.email_date)}</span>
                    </div>
                    <div class="email-subject">${escapeHtml(match.email_subject)}</div>
                    <span class="po-badge"><i class="fa-solid fa-file-invoice"></i> Matched PO: ${escapeHtml(match.po_number)}</span>
                </div>
                <div class="excel-match-details">
                    <div class="excel-row-info">
                        <span class="sheet-badge"><i class="fa-solid fa-table"></i> Sheet: ${escapeHtml(match.sheet)}</span>
                        <span>Row: ${match.row}</span>
                    </div>
                    <div class="excel-data-grid">
                        <span class="grid-label">Client:</span>
                        <span class="grid-value">${escapeHtml(match.client)}</span>
                        
                        <span class="grid-label">Branch:</span>
                        <span class="grid-value">${escapeHtml(match.branch)}</span>
                        
                        <span class="grid-label">Ticket:</span>
                        <span class="grid-value">${escapeHtml(match.ticket)}</span>

                        <span class="grid-label">Invoice #:</span>
                        <span class="grid-value">${escapeHtml(match.invoice_num || "N/A")}</span>
                        
                        <span class="grid-label">Current Status:</span>
                        <span class="grid-value">${escapeHtml(match.current_complain_status || "N/A")}</span>
                    </div>
                    <div class="proposal-controls">
                        <div class="control-group">
                            <label>Complain Status</label>
                            <select class="proposed-complain-status" data-index="${index}">
                                <option value="" ${match.proposed_complain_status === match.current_complain_status ? 'selected' : ''}>No Change</option>
                                <option value="Payment Received" ${match.proposed_complain_status === 'Payment Received' ? 'selected' : ''}>Payment Received</option>
                                <option value="Payment Pending" ${match.proposed_complain_status === 'Payment Pending' ? 'selected' : ''}>Payment Pending</option>
                                <option value="Approval Received" ${match.proposed_complain_status === 'Approval Received' ? 'selected' : ''}>Approval Received</option>
                                <option value="Approval Waiting" ${match.proposed_complain_status === 'Approval Waiting' ? 'selected' : ''}>Approval Waiting</option>
                                <option value="Invoice Ready" ${match.proposed_complain_status === 'Invoice Ready' ? 'selected' : ''}>Invoice Ready</option>
                                <option value="Cancel" ${match.proposed_complain_status === 'Cancel' ? 'selected' : ''}>Cancel</option>
                            </select>
                        </div>
                        <div class="control-group">
                            <label>Approval Status</label>
                            <select class="proposed-approval-status" data-index="${index}">
                                <option value="" ${match.proposed_approval_status === '' ? 'selected' : ''}>No Change</option>
                                <option value="Approved" ${match.proposed_approval_status === 'Approved' ? 'selected' : ''}>Approved</option>
                                <option value="Pending" ${match.proposed_approval_status === 'Pending' ? 'selected' : ''}>Pending</option>
                            </select>
                        </div>
                        <div class="control-group" style="grid-column: span 2;">
                            <label>Payment Status</label>
                            <select class="proposed-payment-status" data-index="${index}">
                                <option value="" ${match.proposed_payment_status === '' ? 'selected' : ''}>No Change</option>
                                <option value="Received" ${match.proposed_payment_status === 'Received' ? 'selected' : ''}>Received</option>
                                <option value="Pending" ${match.proposed_payment_status === 'Pending' ? 'selected' : ''}>Pending</option>
                            </select>
                        </div>
                    </div>
                </div>
            `;
            matchesList.appendChild(card);
        });

        // Add event listeners to newly created checkboxes
        const checkboxes = document.querySelectorAll(".match-select-checkbox");
        checkboxes.forEach(cb => {
            cb.addEventListener("change", updateActionBar);
        });
        updateActionBar();
    }

    // Select All
    selectAllCheckbox.addEventListener("change", () => {
        const checkboxes = document.querySelectorAll(".match-select-checkbox");
        checkboxes.forEach(cb => {
            cb.checked = selectAllCheckbox.checked;
        });
        updateActionBar();
    });

    // Update Action Bar Sync buttons
    function updateActionBar() {
        const checkboxes = document.querySelectorAll(".match-select-checkbox:checked");
        selectedCountSpan.textContent = checkboxes.length;
        syncAllBtn.disabled = checkboxes.length === 0;
        
        const allCheckboxes = document.querySelectorAll(".match-select-checkbox");
        if (allCheckboxes.length > 0) {
            selectAllCheckbox.checked = checkboxes.length === allCheckboxes.length;
        }
    }

    // Approve & Sync Selected
    syncAllBtn.addEventListener("click", async () => {
        const checkedBoxes = document.querySelectorAll(".match-select-checkbox:checked");
        if (checkedBoxes.length === 0) return;

        const updatesToApply = [];
        checkedBoxes.forEach(cb => {
            const idx = parseInt(cb.dataset.index);
            const matchData = activeMatches[idx];
            
            const compStatusSelect = document.querySelector(`.proposed-complain-status[data-index="${idx}"]`);
            const appStatusSelect = document.querySelector(`.proposed-approval-status[data-index="${idx}"]`);
            const payStatusSelect = document.querySelector(`.proposed-payment-status[data-index="${idx}"]`);
            
            updatesToApply.push({
                email_id: matchData.email_id,
                email_subject: matchData.email_subject,
                sheet: matchData.sheet,
                row: matchData.row,
                proposed_complain_status: compStatusSelect.value || null,
                proposed_approval_status: appStatusSelect.value || null,
                proposed_payment_status: payStatusSelect.value || null
            });
        });

        showLoading(`Writing ${updatesToApply.length} updates to Excel sheet. Please wait...`);
        try {
            const res = await fetch("/api/approve", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ updates: updatesToApply })
            });
            const data = await res.json();

            if (data.success) {
                showToast(`Successfully updated ${data.updated_count} rows in Excel file.`, "success");
                
                // Remove sync'd records from activeMatches
                const idsToRemove = updatesToApply.map(upd => upd.email_id);
                activeMatches = activeMatches.filter(m => !idsToRemove.includes(m.email_id));
                
                syncedCountToday += data.updated_count;
                statSynced.textContent = syncedCountToday;
                
                renderMatches();
            } else {
                showToast(data.error || "Failed to update Excel file.", "error");
            }
        } catch (err) {
            showToast("Network error syncing with server", "error");
        } finally {
            hideLoading();
        }
    });

    // Helper functions
    function showLoading(text) {
        loadingText.textContent = text;
        loadingOverlay.classList.remove("hidden");
    }

    function hideLoading() {
        loadingOverlay.classList.add("hidden");
    }

    function showToast(message, type = "success") {
        toast.className = `toast ${type}`;
        toast.innerHTML = `<i class="fa-solid ${type === 'success' ? 'fa-circle-check' : 'fa-circle-exclamation'}"></i> ${message}`;
        toast.classList.remove("hidden");
        
        setTimeout(() => {
            toast.classList.add("hidden");
        }, 4000);
    }

    function escapeHtml(str) {
        if (!str) return "";
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    // Initial Load
    loadSettings();
});
