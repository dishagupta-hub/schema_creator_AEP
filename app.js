/* ═══════════════════════════════════════════════════════════════════════════
   AEP Schema Creator — Frontend Logic
   Parses Excel, builds XDM JSON, and calls the backend to create schemas.
   ═══════════════════════════════════════════════════════════════════════════ */

(function () {
    "use strict";

    // ─── DOM refs ───────────────────────────────────────────────────────────
    const dropZone          = document.getElementById("dropZone");
    const fileInput         = document.getElementById("fileInput");
    const fileInfo          = document.getElementById("fileInfo");
    const fileName          = document.getElementById("fileName");
    const removeFileBtn     = document.getElementById("removeFile");

    const previewSection    = document.getElementById("previewSection");
    const previewBody       = document.getElementById("previewBody");
    const rowCount          = document.getElementById("rowCount");

    const credentialsSection = document.getElementById("credentialsSection");
    const createSchemaBtn   = document.getElementById("createSchemaBtn");
    const btnLoader         = document.getElementById("btnLoader");

    const resultSection     = document.getElementById("resultSection");
    const resultBadge       = document.getElementById("resultBadge");
    const resultTitle       = document.getElementById("resultTitle");
    const resultMessage     = document.getElementById("resultMessage");
    const resultDetails     = document.getElementById("resultDetails");
    const schemaIdDisplay   = document.getElementById("schemaIdDisplay");
    const responseJson      = document.getElementById("responseJson");

    // ─── State ──────────────────────────────────────────────────────────────
    let parsedFields = [];

    // ─── Accepted XDM types ─────────────────────────────────────────────────
    const VALID_TYPES = new Set([
        "string", "integer", "number", "boolean",
        "date", "datetime", "object", "array",
        "double", "long", "byte"
    ]);

    // ═══════════════════════════════════════════════════════════════════════
    // File Upload Handling
    // ═══════════════════════════════════════════════════════════════════════

    // -- Click the drop zone to trigger file picker
    dropZone.addEventListener("click", (e) => {
        if (e.target.tagName === "LABEL" || e.target.tagName === "INPUT") return;
        fileInput.click();
    });

    // -- Drag & drop
    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("drag-over");
    });
    dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));
    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("drag-over");
        const files = e.dataTransfer.files;
        if (files.length) handleFile(files[0]);
    });

    // -- File input change
    fileInput.addEventListener("change", () => {
        if (fileInput.files.length) handleFile(fileInput.files[0]);
    });

    // -- Remove file
    removeFileBtn.addEventListener("click", resetUpload);

    function resetUpload() {
        parsedFields = [];
        fileInput.value = "";
        fileInfo.classList.add("hidden");
        dropZone.classList.remove("hidden");
        previewSection.classList.add("hidden");
        credentialsSection.classList.add("hidden");
        resultSection.classList.add("hidden");
    }

    // ═══════════════════════════════════════════════════════════════════════
    // Parse Excel
    // ═══════════════════════════════════════════════════════════════════════

    function handleFile(file) {
        if (!file.name.match(/\.xlsx?$/i)) {
            alert("Please upload a valid .xlsx file.");
            return;
        }

        fileName.textContent = file.name;
        fileInfo.classList.remove("hidden");
        dropZone.classList.add("hidden");

        const reader = new FileReader();
        reader.onload = (e) => {
            try {
                const data = new Uint8Array(e.target.result);
                const workbook = XLSX.read(data, { type: "array" });
                const sheet = workbook.Sheets[workbook.SheetNames[0]];
                const rows = XLSX.utils.sheet_to_json(sheet, { defval: "" });

                if (!rows.length) {
                    alert("The uploaded file appears to be empty.");
                    resetUpload();
                    return;
                }

                // Detect column headers (flexible matching)
                const sampleKeys = Object.keys(rows[0]);
                const colNameKey = sampleKeys.find(k =>
                    /column\s*name|field\s*(name|path)/i.test(k)
                ) || sampleKeys[0];

                const dataTypeKey = sampleKeys.find(k =>
                    /data\s*type|type/i.test(k)
                ) || sampleKeys[1];

                if (!colNameKey || !dataTypeKey) {
                    alert("Could not find 'Column Name' and 'Data Type' columns. Please check your file.");
                    resetUpload();
                    return;
                }

                parsedFields = rows
                    .map(row => ({
                        columnName: String(row[colNameKey] || "").trim(),
                        dataType:   String(row[dataTypeKey] || "").trim().toLowerCase(),
                    }))
                    .filter(f => f.columnName && f.dataType);

                // Validate types
                const invalidTypes = parsedFields.filter(f => !VALID_TYPES.has(f.dataType));
                if (invalidTypes.length) {
                    const names = invalidTypes.map(f => `"${f.dataType}" (${f.columnName})`).join(", ");
                    alert(`Warning: Unrecognized data types found — ${names}.\nThey will default to "string".`);
                }

                renderPreview();
            } catch (err) {
                console.error(err);
                alert("Error reading the Excel file: " + err.message);
                resetUpload();
            }
        };
        reader.readAsArrayBuffer(file);
    }

    // ═══════════════════════════════════════════════════════════════════════
    // Preview Table
    // ═══════════════════════════════════════════════════════════════════════

    function renderPreview() {
        previewBody.innerHTML = "";

        parsedFields.forEach((field, idx) => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td style="color:var(--text-muted)">${idx + 1}</td>
                <td><code style="color:var(--accent-2);background:rgba(250,100,0,0.08);padding:2px 6px;border-radius:4px">${escapeHtml(field.columnName)}</code></td>
                <td>${typeBadge(field.dataType)}</td>
            `;
            previewBody.appendChild(tr);
        });

        rowCount.textContent = `${parsedFields.length} field${parsedFields.length !== 1 ? "s" : ""} detected`;
        previewSection.classList.remove("hidden");
        credentialsSection.classList.remove("hidden");
        resultSection.classList.add("hidden");

        // Smooth scroll to preview
        previewSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function typeBadge(type) {
        const colors = {
            string:   "#818cf8",
            integer:  "#38bdf8",
            long:     "#38bdf8",
            byte:     "#38bdf8",
            number:   "#22d3ee",
            double:   "#22d3ee",
            boolean:  "#a78bfa",
            date:     "#fb923c",
            datetime: "#f97316",
            object:   "#4ade80",
            array:    "#34d399",
        };
        const c = colors[type] || "#94a3b8";
        return `<span style="color:${c};background:${c}15;padding:3px 10px;border-radius:4px;font-size:0.82rem;font-weight:600">${escapeHtml(type)}</span>`;
    }

    function escapeHtml(str) {
        const d = document.createElement("div");
        d.textContent = str;
        return d.innerHTML;
    }

    // ═══════════════════════════════════════════════════════════════════════
    // Create Schema
    // ═══════════════════════════════════════════════════════════════════════

    createSchemaBtn.addEventListener("click", async () => {
        const schemaName  = document.getElementById("schemaName").value.trim();
        const schemaClass = document.getElementById("schemaClass").value;
        const apiKey      = document.getElementById("apiKey").value.trim();
        const orgId       = document.getElementById("orgId").value.trim();
        const sandbox     = document.getElementById("sandbox").value.trim() || "prod";
        const tenantId    = document.getElementById("tenantId").value.trim();
        const accessToken = document.getElementById("accessToken").value.trim();

        // Validate
        const missing = [];
        if (!schemaName)    missing.push("Schema Name");
        if (!apiKey)        missing.push("API Key");
        if (!orgId)         missing.push("Organization ID");
        if (!tenantId)      missing.push("Tenant ID");
        if (!accessToken)   missing.push("Access Token");
        if (!parsedFields.length) missing.push("Excel file");

        if (missing.length) {
            alert("Please fill in: " + missing.join(", "));
            return;
        }

        // Show loading
        createSchemaBtn.disabled = true;
        btnLoader.classList.remove("hidden");
        document.querySelector(".btn-text").textContent = "Creating…";

        try {
            const payload = {
                schemaName,
                schemaClass,
                apiKey,
                orgId,
                sandbox,
                tenantId,
                accessToken,
                fields: parsedFields,
            };

            const resp = await fetch("/api/create-schema", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            const data = await resp.json();
            showResult(data, resp.ok);
        } catch (err) {
            showResult({ success: false, error: err.message }, false);
        } finally {
            createSchemaBtn.disabled = false;
            btnLoader.classList.add("hidden");
            document.querySelector(".btn-text").textContent = "Create Schema in AEP";
        }
    });

    // ═══════════════════════════════════════════════════════════════════════
    // Display Result
    // ═══════════════════════════════════════════════════════════════════════

    function showResult(data, ok) {
        resultSection.classList.remove("hidden");

        if (ok && data.success) {
            resultBadge.textContent = "✓";
            resultBadge.className = "step-badge result-badge";
            resultTitle.textContent = "Schema Created Successfully!";
            resultMessage.textContent = data.message || "Your schema has been created in Adobe Experience Platform.";

            resultDetails.classList.remove("hidden");
            const fgLine = data.fieldGroupId ? `\nField Group ID: ${data.fieldGroupId}` : "";
            schemaIdDisplay.textContent = (data.schemaId || "—") + fgLine;
            responseJson.textContent = JSON.stringify(data.response || data, null, 2);
        } else {
            resultBadge.textContent = "✕";
            resultBadge.className = "step-badge result-badge error-badge";
            resultTitle.textContent = "Schema Creation Failed";
            resultMessage.textContent = data.error || "An unknown error occurred.";

            if (data.detail) {
                resultDetails.classList.remove("hidden");
                schemaIdDisplay.textContent = "—";
                responseJson.textContent = typeof data.detail === "string"
                    ? data.detail
                    : JSON.stringify(data.detail, null, 2);
            } else {
                resultDetails.classList.add("hidden");
            }
        }

        resultSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }

})();
