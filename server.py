"""
AEP Schema Creator — Flask Backend
Serves the frontend and proxies schema creation requests to Adobe Experience Platform.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests as http_requests
import os
import json

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

# ─── Serve frontend ────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(".", path)


# ─── AEP API endpoints ─────────────────────────────────────────────────────────
AEP_BASE = "https://platform.adobe.io/data/foundation/schemaregistry/tenant"
AEP_SCHEMAS_URL      = f"{AEP_BASE}/schemas"
AEP_FIELDGROUPS_URL  = f"{AEP_BASE}/fieldgroups"

# XDM class IDs
CLASS_MAP = {
    "profile":          "https://ns.adobe.com/xdm/context/profile",
    "experienceevent":  "https://ns.adobe.com/xdm/context/experienceevent",
}

# Map simple types to XDM types
XDM_TYPE_MAP = {
    "string":   {"type": "string"},
    "integer":  {"type": "integer"},
    "long":     {"type": "integer"},
    "byte":     {"type": "integer"},
    "number":   {"type": "number"},
    "double":   {"type": "number"},
    "boolean":  {"type": "boolean"},
    "date":     {"type": "string", "format": "date"},
    "datetime": {"type": "string", "format": "date-time"},
    "object":   {"type": "object"},
    "array":    {"type": "array", "items": {"type": "string"}},
}


def check_case_conflicts(fields):
    """
    Detect fields that differ only in casing (e.g. 'region' vs 'Region').
    Returns a list of conflict messages, empty if no conflicts.
    """
    # Collect all individual path parts at each nesting level
    level_names = {}  # key = (depth, lowercase_name), value = set of original casings
    for field in fields:
        parts = field["columnName"].split(".")
        for i, part in enumerate(parts):
            key = (i, part.lower())
            if key not in level_names:
                level_names[key] = set()
            level_names[key].add(part)

    conflicts = []
    for (depth, lower_name), casings in level_names.items():
        if len(casings) > 1:
            conflicts.append(
                f"Field '{lower_name}' has inconsistent casing in your file: {', '.join(sorted(casings))}. "
                f"Use one consistent name."
            )
    return conflicts


def fetch_existing_field_names(headers):
    """
    Fetch existing tenant field groups from AEP and extract all defined field names
    so we can warn about case conflicts with existing fields.
    Returns a dict: lowercase_name -> original_name as defined in AEP.
    """
    existing = {}
    try:
        resp = http_requests.get(
            AEP_FIELDGROUPS_URL,
            headers={**headers, "Accept": "application/vnd.adobe.xed-id+json"},
            timeout=15,
        )
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            for fg in results:
                title = fg.get("title", "")
                # We only need the title-level info for a lightweight check
                fg_id = fg.get("$id", "")
                if fg_id:
                    existing[title.lower()] = title
    except Exception:
        pass  # Non-critical — we'll still proceed if this fails
    return existing


def build_nested_properties(fields):
    """
    Convert a flat list of dot-path fields into a nested XDM properties structure.
    Example: B2C.address.city → { "B2C": { "type":"object", "properties": { "address": { ... "city": ... } } } }
    """
    root = {}

    for field in fields:
        col_name = field["columnName"]
        data_type = field["dataType"].lower().strip()
        parts = col_name.split(".")

        current = root
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                # Leaf node — set the XDM type
                xdm_type = XDM_TYPE_MAP.get(data_type, {"type": "string"})
                current[part] = {
                    "title": part,
                    **xdm_type,
                }
            else:
                # Intermediate node — ensure it's an object container
                if part not in current:
                    current[part] = {
                        "title": part,
                        "type": "object",
                        "properties": {},
                    }
                elif "properties" not in current[part]:
                    current[part]["properties"] = {}
                current = current[part]["properties"]

    return root


def get_aep_headers(access_token, api_key, org_id, sandbox):
    """Build common AEP API headers."""
    return {
        "Authorization":      f"Bearer {access_token}",
        "x-api-key":          api_key,
        "x-gw-ims-org-id":    org_id,
        "x-sandbox-name":     sandbox,
        "Content-Type":       "application/json",
        "Accept":             "application/vnd.adobe.xed-full+json; version=1",
    }


@app.route("/api/create-schema", methods=["POST"])
def create_schema():
    """
    Two-step AEP schema creation:
      Step 1 — Create a Field Group (mixin) with the custom fields
      Step 2 — Create the Schema referencing the class + field group via allOf
    """
    try:
        body = request.get_json(force=True)

        # Extract credentials
        api_key       = body.get("apiKey", "").strip()
        org_id        = body.get("orgId", "").strip()
        sandbox       = body.get("sandbox", "prod").strip()
        access_token  = body.get("accessToken", "").strip()
        tenant_id     = body.get("tenantId", "").strip()

        # Schema config
        schema_name   = body.get("schemaName", "").strip()
        schema_class  = body.get("schemaClass", "profile").lower().strip()
        fields        = body.get("fields", [])

        # Validation
        missing = []
        if not api_key:      missing.append("API Key")
        if not org_id:       missing.append("Organization ID")
        if not access_token: missing.append("Access Token")
        if not tenant_id:    missing.append("Tenant ID")
        if not schema_name:  missing.append("Schema Name")
        if not fields:       missing.append("Fields (upload an Excel file)")
        if missing:
            return jsonify({"success": False, "error": f"Missing required fields: {', '.join(missing)}"}), 400

        # Check for case conflicts within uploaded fields
        case_conflicts = check_case_conflicts(fields)
        if case_conflicts:
            return jsonify({
                "success": False,
                "error": "Field name casing conflicts detected in your file. AEP requires consistent casing.",
                "detail": case_conflicts,
            }), 400

        # Build nested properties from flat field list
        nested_props = build_nested_properties(fields)
        class_id = CLASS_MAP.get(schema_class, CLASS_MAP["profile"])
        headers = get_aep_headers(access_token, api_key, org_id, sandbox)

        # ── Step 1: Create field group ──────────────────────────────────────
        fg_payload = {
            "type": "object",
            "title": f"{schema_name} Field Group",
            "description": f"Custom field group for {schema_name}, created via AEP Schema Creator",
            "meta:intendedToExtend": [class_id],
            "definitions": {
                "customFields": {
                    "type": "object",
                    "properties": {
                        f"_{tenant_id}": {
                            "type": "object",
                            "properties": nested_props,
                        }
                    },
                }
            },
            "allOf": [
                {
                    "$ref": "#/definitions/customFields",
                }
            ],
        }

        fg_resp = http_requests.post(AEP_FIELDGROUPS_URL, headers=headers, json=fg_payload, timeout=30)

        if fg_resp.status_code not in (200, 201):
            error_detail = fg_resp.text
            try:
                error_detail = fg_resp.json()
            except Exception:
                pass
            return jsonify({
                "success": False,
                "error": f"Field Group creation failed (HTTP {fg_resp.status_code})",
                "detail": error_detail,
            }), fg_resp.status_code

        fg_data = fg_resp.json()
        fg_id = fg_data.get("$id", "")

        # ── Step 2: Create schema referencing class + field group ────────────
        schema_payload = {
            "type": "object",
            "title": schema_name,
            "description": f"Schema created via AEP Schema Creator tool",
            "allOf": [
                {"$ref": class_id},
                {"$ref": fg_id},
            ],
        }

        schema_resp = http_requests.post(AEP_SCHEMAS_URL, headers=headers, json=schema_payload, timeout=30)

        if schema_resp.status_code in (200, 201):
            schema_data = schema_resp.json()
            return jsonify({
                "success": True,
                "message": "Schema and Field Group created successfully!",
                "schemaId": schema_data.get("$id", ""),
                "fieldGroupId": fg_id,
                "response": schema_data,
            })
        else:
            error_detail = schema_resp.text
            try:
                error_detail = schema_resp.json()
            except Exception:
                pass
            return jsonify({
                "success": False,
                "error": f"Schema creation failed (HTTP {schema_resp.status_code}). Field Group was created with ID: {fg_id}",
                "detail": error_detail,
            }), schema_resp.status_code

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─── Run ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV", "development") == "development"
    print(f"AEP Schema Creator running at http://localhost:{port}")
    app.run(debug=debug, host="0.0.0.0", port=port)
